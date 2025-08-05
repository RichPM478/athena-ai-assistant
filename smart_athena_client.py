# smart_athena_client.py - Athena with real AI intelligence!
"""
ELI5: This is the upgraded Athena that can actually understand what you're asking
and intelligently figure out how to help you!
"""

import asyncio
import json
from typing import Dict, List, Any
from robust_file_server import RobustFileServer
from ai_brain import AthenaBrain

class SmartAthenaClient:
    def __init__(self):
        """
        ELI5: Create the smart Athena with AI brain connected
        """
        self.servers = {}
        self.ai_brain = None
        self.name = "Smart Athena AI Assistant"
        print(f"🧠 Initializing {self.name}...")
    
    async def initialize_ai_brain(self):
        """
        ELI5: Start up Athena's AI brain
        """
        try:
            self.ai_brain = AthenaBrain()
            print("✅ AI brain successfully connected!")
            return True
        except Exception as e:
            print(f"❌ Failed to initialize AI brain: {e}")
            print("💡 Falling back to basic keyword matching...")
            return False
    
    async def add_server(self, server_name: str, server_instance):
        """
        ELI5: Connect a new helper (server) to Athena
        """
        self.servers[server_name] = server_instance
        tools_info = server_instance.get_available_tools()
        print(f"✅ Connected to {server_name} with {len(tools_info['tools'])} tools")
        return tools_info
    
    def get_all_available_tools(self) -> Dict[str, Any]:
        """
        ELI5: Get a list of everything Athena can do
        """
        all_tools = {}
        for server_name, server in self.servers.items():
            tools_info = server.get_available_tools()
            all_tools[server_name] = tools_info
        return all_tools
    
    async def process_intelligent_query(self, user_query: str) -> str:
        """
        ELI5: The main intelligence function - understand the user and take action
        """
        print(f"🤔 Thinking about: '{user_query}'")
        
        # Step 1: AI understands the query and creates an action plan
        if self.ai_brain:
            available_tools = self.get_all_available_tools()
            understanding = await self.ai_brain.understand_query(user_query, available_tools)
            
            print(f"🧠 AI Understanding: {understanding['understanding']}")
            print(f"📊 Confidence: {understanding['confidence']}")
            
            # Tell user what we're doing
            initial_response = understanding.get('response_to_user', 'Let me help you with that...')
            print(f"💬 Athena: {initial_response}")
            
            # Step 2: Execute the action plan
            action_results = []
            for action in understanding.get('action_plan', []):
                print(f"🔧 Executing: {action['server']}.{action['tool']}")
                print(f"   Reasoning: {action['reasoning']}")
                print(f"   Parameters: {action.get('parameters', {})}")
                
                # FIX: Normalize server names (AI keeps adding spaces!)
                server_name = action['server'].strip().replace(' ', '_').replace('_server', '').replace('_srv', '')
                tool_name = action['tool']
                
                # Common server name mappings
                server_mappings = {
                    'files_server': 'files',
                    'file_server': 'files',
                    'file': 'files',
                    'email_server': 'email',
                    'calendar_server': 'calendar'
                }
                
                # Apply mapping if exists
                if server_name in server_mappings:
                    server_name = server_mappings[server_name]
                
                # FIX: Normalize file paths (AI sometimes sends absolute paths)
                parameters = action.get('parameters', {})
                if 'path' in parameters:
                    original_path = parameters['path']
                    # Remove leading slashes and convert to relative path
                    normalized_path = original_path.lstrip('/\\').replace('\\', '/')
                    parameters['path'] = normalized_path
                    print(f"🔍 DEBUG - Path normalized: '{original_path}' → '{normalized_path}'")
                
                print(f"🔍 DEBUG - AI wanted: '{action['server']}', normalized to: '{server_name}'")
                print(f"🔍 DEBUG - Available servers: {list(self.servers.keys())}")
                
                result = await self.call_tool(
                    server_name, 
                    tool_name, 
                    **parameters  # Use normalized parameters
                )
                
                # DEBUG: Print the raw result
                print(f"🔍 DEBUG - Raw tool result: {json.dumps(result, indent=2)}")
                
                action_results.append({
                    **result,
                    'server': server_name,  # Use normalized name
                    'tool': action['tool']
                })
            
            # Step 3: AI synthesizes the results into a natural response
            if action_results:
                print(f"🔄 Synthesizing {len(action_results)} results...")
                final_response = await self.ai_brain.synthesize_results(user_query, action_results)
            else:
                final_response = initial_response
            
            # Step 4: Remember this conversation
            self.ai_brain.add_to_conversation_history(user_query, final_response)
            
            return final_response
        
        else:
            # Fallback to simple keyword matching if AI brain isn't available
            return await self._fallback_simple_processing(user_query)
    
    async def call_tool(self, server_name: str, tool_name: str, **kwargs):
        """
        ELI5: Ask a specific server to do a specific task
        """
        if server_name not in self.servers:
            return {
                "success": False,
                "error": f"Server '{server_name}' not found. Available: {list(self.servers.keys())}"
            }
        
        server = self.servers[server_name]
        result = await server.call_tool(tool_name, **kwargs)
        
        # Add metadata
        if isinstance(result, dict):
            result["handled_by"] = server_name
        
        return result
    
    async def _fallback_simple_processing(self, query: str) -> str:
        """
        ELI5: Simple backup processing if AI brain isn't working
        """
        query_lower = query.lower()
        
        if any(word in query_lower for word in ["list", "show", "files"]):
            result = await self.call_tool("files", "list_files", directory=".")
            if result.get("success"):
                files = result["result"]["files"]
                return f"I found {len(files)} files: " + ", ".join([f['name'] for f in files[:5]])
            else:
                return f"Error listing files: {result.get('error', 'Unknown error')}"
        
        elif any(word in query_lower for word in ["read", "open"]):
            return "I'd love to read a file for you! Please specify which file, like 'read test.txt'"
        
        else:
            return "I'm not sure how to help with that. Try 'list files' or 'read [filename]'"
    
    async def interactive_mode(self):
        """
        ELI5: Start a conversation with the user
        """
        print(f"\n🌟 Welcome to {self.name}!")
        print("I'm powered by AI and can understand natural language!")
        print("\nTry asking me things like:")
        print("  - 'What files do I have?'")
        print("  - 'Show me my text documents'")
        print("  - 'Read my meeting notes'")
        print("  - 'Find files from this week'")
        print("\nOr use direct commands like 'files.list_files' or type 'help'")
        
        while True:
            try:
                user_input = input("\n💬 You: ").strip()
                
                if user_input.lower() in ["quit", "exit", "bye"]:
                    print("👋 Goodbye! It was great helping you!")
                    break
                
                elif user_input.lower() in ["help", "what can you do"]:
                    print("\n🛠️ I can help you with:")
                    capabilities = self._get_capability_summary()
                    for cap in capabilities:
                        print(f"  • {cap}")
                    continue
                
                elif "." in user_input and any(server in user_input for server in self.servers.keys()):
                    # Direct tool call
                    result = await self._parse_direct_tool_call(user_input)
                    print(f"\n🤖 Result: {json.dumps(result, indent=2)}")
                
                else:
                    # AI-powered natural language processing
                    response = await self.process_intelligent_query(user_input)
                    print(f"\n🤖 Athena: {response}")
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Oops, something went wrong: {e}")
                print("💡 Try rephrasing your question or type 'help'")
    
    async def _parse_direct_tool_call(self, user_input: str):
        """
        ELI5: Handle direct commands like "files.list_files directory=."
        """
        try:
            parts = user_input.split()
            server_tool = parts[0]
            params = parts[1:]
            
            server_name, tool_name = server_tool.split(".", 1)
            
            kwargs = {}
            for param in params:
                if "=" in param:
                    key, value = param.split("=", 1)
                    kwargs[key] = value
            
            return await self.call_tool(server_name, tool_name, **kwargs)
            
        except Exception as e:
            return {"success": False, "error": f"Failed to parse command: {e}"}
    
    def _get_capability_summary(self):
        """
        ELI5: Simple summary of capabilities
        """
        capabilities = []
        for server_name, server in self.servers.items():
            tools_info = server.get_available_tools()
            for tool in tools_info["tools"]:
                capabilities.append(f"{server_name}.{tool['name']}: {tool['description']}")
        return capabilities
    
    async def demo_mode(self):
        """
        ELI5: Show off what smart Athena can do!
        """
        print("\n🎭 DEMO MODE: Let me show you what I can do!")
        
        demo_queries = [
            "What files do I have?",
            "Show me my text files",
            "Can you read my test document?",
            "Find all my documents"
        ]
        
        for query in demo_queries:
            print(f"\n" + "="*50)
            print(f"🎯 Demo Query: '{query}'")
            print("-" * 30)
            
            response = await self.process_intelligent_query(query)
            print(f"\n🤖 Final Response: {response}")
            
            # Pause between demos
            input("\n⏸️ Press Enter for next demo...")
        
        print("\n🎉 Demo complete! Pretty cool, right?")

async def main():
    """
    ELI5: Start up Smart Athena and show her off!
    """
    # Create Smart Athena
    athena = SmartAthenaClient()
    
    # Initialize AI brain
    ai_ready = await athena.initialize_ai_brain()
    if not ai_ready:
        print("⚠️ AI brain not available, but basic functions will still work")
    
    # Connect file server
    file_server = RobustFileServer("./data")
    await athena.add_server("files", file_server)
    
    # Show capabilities
    print("\n📋 Smart Athena's capabilities:")
    all_tools = athena.get_all_available_tools()
    for server_name, server_info in all_tools.items():
        print(f"\n{server_name} server:")
        for tool in server_info["tools"]:
            print(f"  • {tool['name']}: {tool['description']}")
    
    # Quick test
    print("\n🧪 Quick intelligence test...")
    try:
        test_response = await athena.process_intelligent_query("What files do I have?")
        print(f"🤖 Test response: {test_response}")
        print("✅ Intelligence test passed!")
    except Exception as e:
        print(f"⚠️ Intelligence test failed: {e}")
        print("💡 Continuing anyway...")
    
    # Let user choose what to do
    print("\n" + "="*60)
    print("What would you like to do?")
    print("1. 💬 Interactive chat mode")
    print("2. 🎭 Demo mode (see what I can do)")
    print("3. 🧪 Quick test and exit")
    
    try:
        choice = input("\nChoose (1/2/3): ").strip()
        
        if choice == "1":
            await athena.interactive_mode()
        elif choice == "2":
            await athena.demo_mode()
        else:
            print("✅ Smart Athena is working! Try running again and choosing option 1 or 2.")
    
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error with user input: {e}")
        print("🔄 Defaulting to interactive mode...")
        await athena.interactive_mode()

if __name__ == "__main__":
    asyncio.run(main())