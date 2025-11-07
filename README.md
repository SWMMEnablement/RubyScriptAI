# InfoWorks ICM Ruby Script Runner

An interactive web application for writing, running, and understanding InfoWorks ICM Ruby scripts with AI-powered assistance.

## Features

- **Interactive Code Editor**: Write Ruby scripts with syntax highlighting and line numbers
- **Script Execution**: Run Ruby scripts and see output in real-time
- **AI-Powered Explanations**: Get detailed explanations of what your scripts do
- **AI Assistant**: Ask questions about ICM Ruby scripting and get expert answers
- **Template Library**: Quick-start templates for common ICM tasks
- **Example Scripts**: Learn from 8 example scripts covering basic to advanced topics

## Getting Started

1. Open the web interface
2. Choose from example scripts or load a template
3. Write or modify your Ruby script
4. Click "Run Script" to execute
5. Click "Explain Script" to get AI-powered analysis
6. Ask questions using the AI Assistant

## Example Scripts

1. **Hello World** - Basic script output
2. **Network Info** - Access network properties
3. **Iterate Nodes** - Loop through all nodes
4. **Select Links** - Select objects by criteria
5. **Modify Fields** - Update network object properties
6. **Navigation** - Traverse network topology
7. **Export Example** - Export data with ODEC
8. **Arrays & Loops** - Ruby fundamentals

## ICM Ruby API Quick Reference

### Key Classes
- `WSApplication` - Application access
- `WSOpenNetwork` - Network operations
- `WSRowObject` - Network object (nodes, links)
- `WSNode` / `WSLink` - Specialized objects

### Common Patterns

```ruby
# Get current network
net = WSApplication.current_network

# Iterate nodes
net.row_objects('_nodes').each do |node|
  puts node.id
end

# Modify and commit
node['field_name'] = value
node.write
net.commit('Description')
```

## Technologies

- Python Flask backend
- Ruby 3.2 for script execution
- OpenAI integration for AI features
- CodeMirror for code editing
- Modern responsive web interface

## Security Notice

**⚠️ Important**: This application executes Ruby code on the server. While basic security controls are in place (dangerous operation filtering, timeouts, script size limits), this tool should only be used in trusted, development environments. **Do not expose this application to the public internet** without implementing proper authentication and additional sandboxing.

## Note

This application provides a learning and development environment for ICM Ruby scripts. Full functionality of ICM-specific APIs requires InfoWorks ICM software installation.
