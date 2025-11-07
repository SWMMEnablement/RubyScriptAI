let editor;

document.addEventListener('DOMContentLoaded', function() {
    editor = CodeMirror.fromTextArea(document.getElementById('codeEditor'), {
        mode: 'ruby',
        theme: 'monokai',
        lineNumbers: true,
        indentUnit: 2,
        tabSize: 2,
        lineWrapping: true
    });

    const examples = {
        hello: `# Hello World Example
puts 'Hello from ICM Ruby!'
puts 'This is a simple script demonstration'`,
        
        list_nodes: `# List All Nodes in Network
net = WSApplication.current_network
nodes = net.row_objects('_nodes')

puts "Total nodes in network: #{nodes.length}"
puts "\\nNode details:"

nodes.each do |node|
  puts "ID: #{node.id}, X: #{node.x}, Y: #{node.y}"
end`,
        
        select_links: `# Select Links with Diameter > 300mm
net = WSApplication.current_network
net.clear_selection

count = 0
net.row_objects('_links').each do |link|
  if link['diameter'] && link['diameter'] > 300
    link.selected = true
    count += 1
  end
end

puts "Selected #{count} links with diameter > 300mm"`,
        
        modify_elevation: `# Modify Ground Elevations
net = WSApplication.current_network

count = 0
net.row_objects('_nodes').each do |node|
  if node['ground_level']
    node['ground_level'] = node['ground_level'] + 10.0
    node.write
    count += 1
  end
end

net.commit('Adjusted ground levels by +10.0')
puts "Updated #{count} node elevations"`
    };

    document.getElementById('runScript').addEventListener('click', runScript);
    document.getElementById('explainScript').addEventListener('click', explainScript);
    document.getElementById('askAI').addEventListener('click', askAI);
    document.getElementById('clearOutput').addEventListener('click', clearOutput);
    document.getElementById('loadExample').addEventListener('click', loadExampleFromSelect);
    
    document.getElementById('templateSelect').addEventListener('change', function(e) {
        if (e.target.value) {
            loadTemplate(e.target.value);
        }
    });

    document.getElementById('aiQuestion').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            askAI();
        }
    });

    document.querySelectorAll('.example-card').forEach(card => {
        card.addEventListener('click', function() {
            const exampleType = this.dataset.example;
            if (examples[exampleType]) {
                editor.setValue(examples[exampleType]);
                showNotification('Example loaded!', 'success');
            }
        });
    });
});

function loadExampleFromSelect() {
    const select = document.getElementById('templateSelect');
    if (select.value) {
        loadTemplate(select.value);
    } else {
        showNotification('Please select a template first', 'info');
    }
}

async function loadTemplate(templateType) {
    try {
        const response = await fetch('/api/generate-template', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ task_type: templateType })
        });
        
        const data = await response.json();
        if (data.template) {
            editor.setValue(data.template);
            showNotification('Template loaded!', 'success');
        } else {
            showNotification('Error loading template', 'error');
        }
    } catch (error) {
        showNotification('Failed to load template: ' + error.message, 'error');
    }
}

async function runScript() {
    const script = editor.getValue();
    if (!script.trim()) {
        showNotification('Please write a script first', 'error');
        return;
    }

    const outputDiv = document.getElementById('output');
    outputDiv.innerHTML = '<div class="loading-spinner"></div> Running script...';
    outputDiv.className = 'output-content';

    try {
        const response = await fetch('/api/run-script', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ script })
        });

        const data = await response.json();
        
        if (data.success) {
            outputDiv.className = 'output-content success';
            outputDiv.innerHTML = `<strong>✓ Success!</strong>\n\n${escapeHtml(data.output) || 'Script executed successfully (no output)'}`;
        } else {
            outputDiv.className = 'output-content error';
            outputDiv.innerHTML = `<strong>✗ Error (Exit code: ${data.returncode})</strong>\n\n${escapeHtml(data.error || data.output)}`;
        }
    } catch (error) {
        outputDiv.className = 'output-content error';
        outputDiv.innerHTML = `<strong>✗ Request Failed</strong>\n\n${escapeHtml(error.message)}`;
    }
}

async function explainScript() {
    const script = editor.getValue();
    if (!script.trim()) {
        showNotification('Please write a script first', 'error');
        return;
    }

    const aiDiv = document.getElementById('aiResponse');
    aiDiv.innerHTML = '<div class="loading-spinner"></div> Analyzing script...';
    aiDiv.className = 'ai-content loading';

    try {
        const response = await fetch('/api/explain-script', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ script })
        });

        const data = await response.json();
        
        if (data.explanation) {
            aiDiv.className = 'ai-content';
            aiDiv.innerHTML = formatMarkdown(data.explanation);
        } else {
            aiDiv.className = 'ai-content error';
            aiDiv.innerHTML = `<strong>Error:</strong> ${escapeHtml(data.error)}`;
        }
    } catch (error) {
        aiDiv.className = 'ai-content error';
        aiDiv.innerHTML = `<strong>Request Failed:</strong> ${escapeHtml(error.message)}`;
    }
}

async function askAI() {
    const question = document.getElementById('aiQuestion').value.trim();
    if (!question) {
        showNotification('Please enter a question', 'error');
        return;
    }

    const aiDiv = document.getElementById('aiResponse');
    aiDiv.innerHTML = '<div class="loading-spinner"></div> Thinking...';
    aiDiv.className = 'ai-content loading';

    try {
        const response = await fetch('/api/ask-ai', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ question })
        });

        const data = await response.json();
        
        if (data.answer) {
            aiDiv.className = 'ai-content';
            aiDiv.innerHTML = `<strong>Q: ${escapeHtml(question)}</strong><br><br>${formatMarkdown(data.answer)}`;
            document.getElementById('aiQuestion').value = '';
        } else {
            aiDiv.className = 'ai-content error';
            aiDiv.innerHTML = `<strong>Error:</strong> ${escapeHtml(data.error)}`;
        }
    } catch (error) {
        aiDiv.className = 'ai-content error';
        aiDiv.innerHTML = `<strong>Request Failed:</strong> ${escapeHtml(error.message)}`;
    }
}

function clearOutput() {
    document.getElementById('output').innerHTML = '<p class="placeholder">Script output will appear here...</p>';
    document.getElementById('output').className = 'output-content';
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatMarkdown(text) {
    return text
        .replace(/\n\n/g, '<br><br>')
        .replace(/\n/g, '<br>')
        .replace(/`([^`]+)`/g, '<code>$1</code>')
        .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
        .replace(/\*([^*]+)\*/g, '<em>$1</em>');
}

function showNotification(message, type) {
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 15px 25px;
        background: ${type === 'success' ? '#48bb78' : type === 'error' ? '#e53e3e' : '#4299e1'};
        color: white;
        border-radius: 5px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.2);
        z-index: 1000;
        animation: slideIn 0.3s ease;
    `;
    notification.textContent = message;
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from { transform: translateX(400px); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    @keyframes slideOut {
        from { transform: translateX(0); opacity: 1; }
        to { transform: translateX(400px); opacity: 0; }
    }
`;
document.head.appendChild(style);

// File Management Functions
let currentMarkdown = '';
let currentFilename = 'script.rb';

document.addEventListener('DOMContentLoaded', function() {
    // Existing code runs first...
    
    // File management event listeners
    document.getElementById('uploadBtn').addEventListener('click', () => {
        document.getElementById('fileUpload').click();
    });
    
    document.getElementById('fileUpload').addEventListener('change', handleFileUpload);
    document.getElementById('downloadBtn').addEventListener('click', downloadScript);
    document.getElementById('generateMarkdownBtn').addEventListener('click', generateMarkdown);
    document.getElementById('downloadMarkdownBtn').addEventListener('click', downloadMarkdown);
    
    // Tab switching
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            const tabName = this.dataset.tab;
            switchTab(tabName);
        });
    });
});

async function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const response = await fetch('/api/upload-script', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            editor.setValue(data.content);
            currentFilename = data.filename;
            showNotification(`Uploaded: ${data.filename}`, 'success');
        } else {
            showNotification('Upload failed: ' + data.error, 'error');
        }
    } catch (error) {
        showNotification('Upload error: ' + error.message, 'error');
    }
    
    // Reset file input
    event.target.value = '';
}

async function downloadScript() {
    const script = editor.getValue();
    if (!script.trim()) {
        showNotification('No script to download', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/download-script', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                script: script,
                filename: currentFilename
            })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = currentFilename;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            a.remove();
            showNotification('Script downloaded!', 'success');
        } else {
            showNotification('Download failed', 'error');
        }
    } catch (error) {
        showNotification('Download error: ' + error.message, 'error');
    }
}

async function generateMarkdown() {
    const script = editor.getValue();
    if (!script.trim()) {
        showNotification('Please write a script first', 'error');
        return;
    }
    
    const markdownDiv = document.getElementById('markdownContent');
    markdownDiv.innerHTML = '<div class="loading-spinner"></div> Generating documentation...';
    
    try {
        const response = await fetch('/api/generate-markdown', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                script: script,
                filename: currentFilename
            })
        });
        
        const data = await response.json();
        
        if (data.markdown) {
            currentMarkdown = data.markdown;
            markdownDiv.innerHTML = formatMarkdown(data.markdown);
            document.getElementById('downloadMarkdownBtn').style.display = 'inline-block';
            switchTab('markdown');
            showNotification('Markdown documentation generated!', 'success');
        } else {
            markdownDiv.innerHTML = `<p class="error">Error: ${data.error}</p>`;
            showNotification('Failed to generate markdown', 'error');
        }
    } catch (error) {
        markdownDiv.innerHTML = `<p class="error">Error: ${error.message}</p>`;
        showNotification('Markdown generation error: ' + error.message, 'error');
    }
}

async function downloadMarkdown() {
    if (!currentMarkdown) {
        showNotification('No markdown to download', 'error');
        return;
    }
    
    const mdFilename = currentFilename.replace('.rb', '.md');
    
    try {
        const response = await fetch('/api/download-markdown', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ 
                markdown: currentMarkdown,
                filename: mdFilename
            })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = mdFilename;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            a.remove();
            showNotification('Markdown downloaded!', 'success');
        } else {
            showNotification('Download failed', 'error');
        }
    } catch (error) {
        showNotification('Download error: ' + error.message, 'error');
    }
}

function switchTab(tabName) {
    // Update tab buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });
    
    // Update tab content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    
    if (tabName === 'chat') {
        document.getElementById('chatTab').classList.add('active');
    } else if (tabName === 'markdown') {
        document.getElementById('markdownTab').classList.add('active');
    }
}
