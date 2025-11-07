import os

try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    OpenAI = None

AI_INTEGRATIONS_OPENAI_API_KEY = os.environ.get("AI_INTEGRATIONS_OPENAI_API_KEY")
AI_INTEGRATIONS_OPENAI_BASE_URL = os.environ.get("AI_INTEGRATIONS_OPENAI_BASE_URL")

class AIService:
    def __init__(self):
        self.client = None
        self.ai_available = False
        
        if not OPENAI_AVAILABLE:
            print("Warning: OpenAI package not installed. AI features will be disabled.")
            self.icm_context = self._load_icm_context()
            return
        
        if not AI_INTEGRATIONS_OPENAI_API_KEY or not AI_INTEGRATIONS_OPENAI_BASE_URL:
            print("Warning: AI integration not configured. AI features will be disabled.")
            self.icm_context = self._load_icm_context()
            return
        
        try:
            self.client = OpenAI(
                api_key=AI_INTEGRATIONS_OPENAI_API_KEY,
                base_url=AI_INTEGRATIONS_OPENAI_BASE_URL
            )
            self.ai_available = True
        except Exception as e:
            print(f"Warning: Failed to initialize AI client: {e}")
        
        self.icm_context = self._load_icm_context()
    
    def _load_icm_context(self):
        """Load ICM Ruby documentation for context"""
        context = """
InfoWorks ICM Ruby Scripting API Reference:

Key Classes:
- WSApplication: Top-level application access
  - current_network: Get currently open network
  - version: Get software version
  - message_box(text, title, type): Show message dialog

- WSOpenNetwork: Open network operations
  - row_objects(table_name): Get collection of objects
  - row_object(category, id): Get single object
  - clear_selection: Clear selected objects
  - commit(comment): Commit changes to network

- WSRowObject: Individual network objects (nodes, links, subcatchments)
  - Access fields: object['field_name'] or object.field_name
  - Set fields: object['field_name'] = value
  - selected: Get/set selection state
  - write: Save changes to object

- WSNode & WSLink: Specialized row objects
  - Navigation methods: us_links, ds_links, us_node, ds_node
  - All WSRowObject methods available

Common Table Names:
- '_nodes': All nodes in network
- '_links': All links in network
- '_subcatchments': All subcatchments
- 'hw_node': Hydraulic nodes
- 'hw_conduit': Conduits/pipes
- 'cams_manhole': Manholes (collection networks)

Common Patterns:
1. Iterate through nodes:
   net = WSApplication.current_network
   net.row_objects('_nodes').each do |node|
     # Process each node
   end

2. Select objects by criteria:
   net.clear_selection
   net.row_objects('_links').each do |link|
     link.selected = true if link['diameter'] > 300
   end

3. Modify and commit:
   node['field_name'] = new_value
   node.write
   net.commit('Description of changes')

4. Export/Import with ODEC/ODIC:
   net.odec_export_ex('CSV', config, options, table, file)
   net.odic_import_ex('CSV', config, options, table, file)
"""
        return context
    
    def explain_script(self, script_content):
        """Explain what an ICM Ruby script does"""
        if not self.ai_available or not self.client:
            raise Exception("AI service is not available. Please configure the AI integration.")
        
        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        prompt = f"""You are an expert in InfoWorks ICM Ruby scripting. 
Analyze the following Ruby script and provide a clear, detailed explanation of what it does.
Include:
1. Overall purpose
2. Step-by-step breakdown of main operations
3. Which InfoWorks ICM objects/methods are used
4. Expected outcomes

Script:
{script_content}

Provide a helpful explanation:"""

        response = self.client.chat.completions.create(
            model="gpt-5",
            messages=[
                {"role": "system", "content": f"You are an expert in InfoWorks ICM Ruby scripting. Use this context:\n{self.icm_context}"},
                {"role": "user", "content": prompt}
            ],
            max_completion_tokens=8192
        )
        
        return response.choices[0].message.content
    
    def answer_question(self, question):
        """Answer questions about ICM Ruby scripting"""
        if not self.ai_available or not self.client:
            raise Exception("AI service is not available. Please configure the AI integration.")
        
        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        prompt = f"""You are an expert in InfoWorks ICM Ruby scripting.
Answer the following question clearly and provide code examples when relevant.

Question: {question}

Provide a detailed answer with examples:"""

        response = self.client.chat.completions.create(
            model="gpt-5",
            messages=[
                {"role": "system", "content": f"You are an expert in InfoWorks ICM Ruby scripting. Use this context:\n{self.icm_context}"},
                {"role": "user", "content": prompt}
            ],
            max_completion_tokens=8192
        )
        
        return response.choices[0].message.content
    
    def generate_markdown(self, script_content, script_name="script.rb"):
        """Generate markdown documentation for a Ruby script"""
        if not self.ai_available or not self.client:
            raise Exception("AI service is not available. Please configure the AI integration.")
        
        # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
        # do not change this unless explicitly requested by the user
        prompt = f"""You are an expert in InfoWorks ICM Ruby scripting and technical documentation.
Generate comprehensive markdown documentation for the following Ruby script.

The documentation should include:
1. Title with the script name
2. Description - what the script does
3. Purpose - why you would use this script
4. Prerequisites - what needs to be set up or available
5. Usage instructions - how to run the script
6. Code breakdown - explanation of key sections
7. Expected output - what results to expect
8. Notes and warnings - any important considerations

Script name: {script_name}

Script:
```ruby
{script_content}
```

Generate well-formatted markdown documentation:"""

        response = self.client.chat.completions.create(
            model="gpt-5",
            messages=[
                {"role": "system", "content": f"You are an expert in InfoWorks ICM Ruby scripting and technical documentation. Use this context:\n{self.icm_context}"},
                {"role": "user", "content": prompt}
            ],
            max_completion_tokens=8192
        )
        
        return response.choices[0].message.content
