# ICM Ruby Script Runner

## Project Overview
A web application for running, explaining, and creating InfoWorks ICM Ruby scripts with AI-powered assistance.

## Architecture
- **Backend**: Python Flask (app/main.py)
- **AI Integration**: OpenAI via Replit AI Integrations (app/ai_service.py)
- **Frontend**: HTML/CSS/JavaScript with CodeMirror editor
- **Script Execution**: Ruby 3.2 for executing ICM scripts

## Features
1. Interactive code editor with Ruby syntax highlighting
2. Script execution with output capture
3. AI-powered script explanations
4. AI assistant for ICM Ruby scripting questions
5. Template generator for common ICM tasks
6. Example scripts library
7. Comprehensive API documentation with all ICM Ruby classes and methods
8. File management: Upload/download .rb files
9. Markdown documentation generation with AI
10. GitHub integration: Browse and import .rb and .md files from repositories

## File Structure
```
├── app/
│   ├── main.py           # Flask application
│   ├── ai_service.py     # AI integration service
│   ├── templates/
│   │   ├── index.html    # Main web interface
│   │   └── documentation.html  # API documentation
│   └── static/
│       ├── css/
│       │   ├── style.css
│       │   └── docs.css
│       └── js/app.js
├── examples/             # Example ICM Ruby scripts
│   ├── 01_hello_world.rb
│   ├── 02_network_info.rb
│   ├── 03_iterate_nodes.rb
│   ├── 04_select_links.rb
│   ├── 05_modify_fields.rb
│   ├── 06_navigation.rb
│   ├── 07_export_example.rb
│   └── 08_arrays_loops.rb
└── attached_assets/      # ICM Ruby documentation
```

## ICM Ruby API Reference
Key classes and methods documented:
- WSApplication: Application access and current_network
- WSOpenNetwork: Network operations and row_objects
- WSRowObject: Node/link field access and modification
- ODIC/ODEC: Import/export functionality

## Dependencies
- Python: flask, gunicorn, openai (via Replit AI Integrations), requests
- Ruby: 3.2
- Frontend: CodeMirror for syntax highlighting
- GitHub: Personal Access Token (stored as GITHUB_TOKEN secret)

## Deployment
- **Target**: Autoscale deployment (stateless web application)
- **Production Server**: Gunicorn with 2 workers
- **Run Command**: `gunicorn --bind=0.0.0.0:5000 --reuse-port --workers=2 app.main:app`
- **Port**: 5000
- Debug mode automatically disabled in production

## Recent Changes
- 2025-11-07: Initial project setup with Flask backend, AI service, and web interface
- Created example scripts covering basic to advanced ICM Ruby operations
- Integrated OpenAI for script explanations and Q&A
- Configured production deployment with Gunicorn
- Added security controls (dangerous operation filtering, timeouts, size limits)
- Added comprehensive API documentation page with all ICM Ruby classes
- Fixed deployment imports by using relative imports and proper package structure
- Added file upload/download functionality for .rb files
- Implemented AI-powered markdown documentation generation
- Added GitHub integration for browsing and importing files from repositories

## Notes
- AI integration uses Replit AI Integrations (no API key required, billed to credits)
- Scripts run in isolated Ruby environment with output capture
- Example scripts demonstrate ICM API but require actual InfoWorks ICM environment for full functionality
