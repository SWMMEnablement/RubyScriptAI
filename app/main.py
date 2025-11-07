import os
import subprocess
import tempfile
from flask import Flask, render_template, request, jsonify, send_file
from werkzeug.utils import secure_filename
from .ai_service import AIService
from .github_service import GitHubService

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploaded_scripts'
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024  # 5MB max file size
ai_service = AIService()
github_service = GitHubService()

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/docs')
def documentation():
    return render_template('documentation.html')

@app.route('/api/run-script', methods=['POST'])
def run_script():
    """Execute Ruby script and return output
    
    WARNING: This endpoint executes arbitrary Ruby code without sandboxing.
    Only use in trusted environments. Do not expose to public internet.
    """
    data = request.json
    script_content = data.get('script', '')
    
    if not script_content:
        return jsonify({'error': 'No script provided'}), 400
    
    if len(script_content) > 50000:
        return jsonify({'error': 'Script too large (max 50KB)'}), 400
    
    dangerous_patterns = [
        'system(', 'exec(', '`', 'File.delete', 'FileUtils.rm',
        'require "fileutils"', 'require \'fileutils\'',
        'IO.popen', 'fork', 'spawn'
    ]
    
    for pattern in dangerous_patterns:
        if pattern in script_content:
            return jsonify({
                'error': f'Script contains potentially dangerous operation: {pattern}. For security, this is not allowed.'
            }), 403
    
    try:
        with tempfile.NamedTemporaryFile(mode='w', suffix='.rb', delete=False) as f:
            f.write(script_content)
            script_path = f.name
        
        result = subprocess.run(
            ['ruby', script_path],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        os.unlink(script_path)
        
        return jsonify({
            'success': result.returncode == 0,
            'output': result.stdout,
            'error': result.stderr,
            'returncode': result.returncode
        })
    
    except subprocess.TimeoutExpired:
        os.unlink(script_path) if 'script_path' in locals() else None
        return jsonify({'error': 'Script execution timed out (30s limit)'}), 408
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/explain-script', methods=['POST'])
def explain_script():
    """Use AI to explain Ruby script"""
    data = request.json
    script_content = data.get('script', '')
    
    if not script_content:
        return jsonify({'error': 'No script provided'}), 400
    
    try:
        explanation = ai_service.explain_script(script_content)
        return jsonify({'explanation': explanation})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/ask-ai', methods=['POST'])
def ask_ai():
    """Ask AI questions about ICM Ruby scripting"""
    data = request.json
    question = data.get('question', '')
    
    if not question:
        return jsonify({'error': 'No question provided'}), 400
    
    try:
        answer = ai_service.answer_question(question)
        return jsonify({'answer': answer})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-template', methods=['POST'])
def generate_template():
    """Generate script template for common ICM tasks"""
    data = request.json
    task_type = data.get('task_type', '')
    
    templates = {
        'iterate_nodes': '''# Iterate through all nodes in the network
net = WSApplication.current_network
nodes = net.row_objects('_nodes')

nodes.each do |node|
  puts "Node ID: #{node.id}"
  puts "X: #{node.x}, Y: #{node.y}"
end
''',
        'iterate_links': '''# Iterate through all links in the network
net = WSApplication.current_network
links = net.row_objects('_links')

links.each do |link|
  puts "Link ID: #{link.id}"
  puts "Upstream Node: #{link.us_node_id}"
  puts "Downstream Node: #{link.ds_node_id}"
end
''',
        'select_by_criteria': '''# Select objects based on criteria
net = WSApplication.current_network
net.clear_selection

net.row_objects('_links').each do |link|
  # Example: Select links with diameter > 300
  if link['diameter'] && link['diameter'] > 300
    link.selected = true
  end
end

puts "Selection complete"
''',
        'modify_fields': '''# Modify field values for network objects
net = WSApplication.current_network

net.row_objects('_nodes').each do |node|
  # Example: Adjust ground level by 10 units
  if node['ground_level']
    node['ground_level'] = node['ground_level'] + 10.0
    node.write
  end
end

net.commit('Adjusted ground levels')
puts "Fields updated successfully"
''',
        'export_csv': '''# Export network data to CSV using ODEC
net = WSApplication.current_network

net.odec_export_ex(
  'CSV',
  'export_config.cfg',
  {'Use Display Names' => true},
  'hw_node', 'nodes.csv',
  'hw_conduit', 'conduits.csv'
)

puts "Export complete"
''',
        'import_data': '''# Import data using ODIC
net = WSApplication.current_network

net.odic_import_ex(
  'CSV',
  'import_config.cfg',
  {'Error File' => 'import_errors.txt'},
  'hw_node',
  'nodes_to_import.csv'
)

puts "Import complete"
'''
    }
    
    template = templates.get(task_type, '')
    if not template:
        return jsonify({'error': 'Invalid template type'}), 400
    
    return jsonify({'template': template})

@app.route('/api/upload-script', methods=['POST'])
def upload_script():
    """Upload a Ruby script file"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not file.filename.lower().endswith('.rb'):
        return jsonify({'error': 'Only .rb files are allowed'}), 400
    
    try:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Read the content to return it
        with open(filepath, 'r') as f:
            content = f.read()
        
        return jsonify({
            'success': True,
            'filename': filename,
            'content': content,
            'message': f'Script {filename} uploaded successfully'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download-script', methods=['POST'])
def download_script():
    """Download the current script as a .rb file"""
    data = request.json
    script_content = data.get('script', '')
    filename = data.get('filename', 'script.rb')
    
    if not script_content:
        return jsonify({'error': 'No script content provided'}), 400
    
    # Ensure filename is safe and ends with .rb
    filename = secure_filename(filename)
    if not filename.endswith('.rb'):
        filename += '.rb'
    
    try:
        # Save to temp file and send
        temp_path = os.path.join(tempfile.gettempdir(), filename)
        with open(temp_path, 'w') as f:
            f.write(script_content)
        
        response = send_file(temp_path, as_attachment=True, download_name=filename)
        
        # Cleanup temp file after sending
        @response.call_on_close
        def cleanup():
            try:
                os.unlink(temp_path)
            except:
                pass
        
        return response
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-markdown', methods=['POST'])
def generate_markdown():
    """Generate markdown documentation for a Ruby script using AI"""
    data = request.json
    script_content = data.get('script', '')
    script_name = data.get('filename', 'script.rb')
    
    if not script_content:
        return jsonify({'error': 'No script content provided'}), 400
    
    try:
        markdown = ai_service.generate_markdown(script_content, script_name)
        return jsonify({'markdown': markdown})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download-markdown', methods=['POST'])
def download_markdown():
    """Download markdown documentation as a .md file"""
    data = request.json
    markdown_content = data.get('markdown', '')
    filename = data.get('filename', 'script.md')
    
    if not markdown_content:
        return jsonify({'error': 'No markdown content provided'}), 400
    
    # Ensure filename is safe and ends with .md
    filename = secure_filename(filename)
    if not filename.endswith('.md'):
        filename += '.md'
    
    try:
        # Save to temp file and send
        temp_path = os.path.join(tempfile.gettempdir(), filename)
        with open(temp_path, 'w') as f:
            f.write(markdown_content)
        
        response = send_file(temp_path, as_attachment=True, download_name=filename)
        
        # Cleanup temp file after sending
        @response.call_on_close
        def cleanup():
            try:
                os.unlink(temp_path)
            except:
                pass
        
        return response
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/list-uploaded-scripts', methods=['GET'])
def list_uploaded_scripts():
    """List all uploaded script files"""
    try:
        files = [f for f in os.listdir(app.config['UPLOAD_FOLDER']) if f.endswith('.rb')]
        return jsonify({'files': files})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/load-uploaded-script/<filename>', methods=['GET'])
def load_uploaded_script(filename):
    """Load an uploaded script by filename"""
    try:
        filename = secure_filename(filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        if not os.path.exists(filepath):
            return jsonify({'error': 'File not found'}), 404
        
        with open(filepath, 'r') as f:
            content = f.read()
        
        return jsonify({'filename': filename, 'content': content})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    import os
    debug_mode = os.environ.get('FLASK_ENV') == 'development'
    app.run(host='0.0.0.0', port=5000, debug=debug_mode)

# GitHub Integration Endpoints
@app.route('/api/github/repositories', methods=['GET'])
def get_github_repositories():
    """Get list of user's GitHub repositories"""
    try:
        if not github_service.is_configured():
            return jsonify({'error': 'GitHub token not configured'}), 401
        
        repos = github_service.get_repositories()
        return jsonify({'repositories': repos})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/github/contents', methods=['GET'])
def get_github_contents():
    """Get contents of a repository directory"""
    repo = request.args.get('repo')
    path = request.args.get('path', '')
    
    if not repo:
        return jsonify({'error': 'Repository name required'}), 400
    
    try:
        if not github_service.is_configured():
            return jsonify({'error': 'GitHub token not configured'}), 401
        
        contents = github_service.get_repository_contents(repo, path)
        return jsonify({'contents': contents})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/github/file', methods=['GET'])
def get_github_file():
    """Get content of a specific file from GitHub"""
    repo = request.args.get('repo')
    path = request.args.get('path')
    
    if not repo or not path:
        return jsonify({'error': 'Repository and path required'}), 400
    
    try:
        if not github_service.is_configured():
            return jsonify({'error': 'GitHub token not configured'}), 401
        
        content = github_service.get_file_content(repo, path)
        return jsonify({'content': content, 'filename': path.split('/')[-1]})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/github/search', methods=['GET'])
def search_github_files():
    """Search for .rb and .md files in user's repositories"""
    query = request.args.get('q', '')
    extension = request.args.get('ext')
    
    try:
        if not github_service.is_configured():
            return jsonify({'error': 'GitHub token not configured'}), 401
        
        results = github_service.search_files(query, extension)
        return jsonify({'results': results})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
