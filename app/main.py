import os
import subprocess
import tempfile
from flask import Flask, render_template, request, jsonify
from ai_service import AIService

app = Flask(__name__)
ai_service = AIService()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/run-script', methods=['POST'])
def run_script():
    """Execute Ruby script and return output"""
    data = request.json
    script_content = data.get('script', '')
    
    if not script_content:
        return jsonify({'error': 'No script provided'}), 400
    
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

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
