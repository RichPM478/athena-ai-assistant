# ai_brain.py - Athena's AI intelligence layer
"""
ELI5: This is Athena's brain that understands what you're asking for
and figures out which tools to use to help you.
"""

import json
import requests
import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime

class AthenaBrain:
    def __init__(self, model_name: str = "llama3.2:3b"):
        """
        ELI5: Create Athena's AI brain and connect it to the local LLM
        """
        self.model_name = model_name
        self.ollama_url = "http://localhost:11434"
        self.conversation_history = []
        print(f"🧠 Initializing Athena's AI brain with {model_name}...")
        
        # Test connection to Ollama
        if not self._test_ollama_connection():
            raise Exception("❌ Can't connect to Ollama. Make sure it's running!")
        
        print("✅ AI brain connected successfully!")
    
    def _test_ollama_connection(self) -> bool:
        """
        ELI5: Check if we can talk to the local AI model
        """
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            return response.status_code == 200
        except:
            return False
    
    async def _call_llm(self, prompt: str, system_prompt: str = None) -> str:
        """
        ELI5: Ask the AI model a question and get an answer
        """
        try:
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False
            }
            
            if system_prompt:
                payload["system"] = system_prompt
            
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "").strip()
            else:
                return f"Error: LLM request failed with status {response.status_code}"
                
        except Exception as e:
            return f"Error calling LLM: {str(e)}"
    
    def _get_available_tools_summary(self, available_tools: Dict[str, Any]) -> str:
        """
        ELI5: Create a simple description of what tools Athena has available
        """
        tools_description = "Available tools:\n"
        for server_name, server_info in available_tools.items():
            tools_description += f"\n{server_name} server:\n"
            for tool in server_info["tools"]:
                tools_description += f"  - {tool['name']}: {tool['description']}\n"
                tools_description += f"    Parameters: {tool['parameters']}\n"
        return tools_description
    
    async def understand_query(self, user_query: str, available_tools: Dict[str, Any]) -> Dict[str, Any]:
        """
        ELI5: The main intelligence function - understand what the user wants
        and figure out which tools to use
        """
        tools_summary = self._get_available_tools_summary(available_tools)
        
        system_prompt = f"""You are Athena, a helpful AI assistant. Your job is to understand what the user wants and decide which tools to use.

{tools_summary}

IMPORTANT: You must respond with a JSON object that has this structure:
{{
    "understanding": "Brief explanation of what the user wants",
    "confidence": 0.8,
    "action_plan": [
        {{
            "server": "server_name",
            "tool": "tool_name", 
            "parameters": {{"param1": "value1"}},
            "reasoning": "Why this tool is needed"
        }}
    ],
    "response_to_user": "What to tell the user while executing the plan"
}}

If you can't determine what to do, set action_plan to an empty list and explain in response_to_user.

Current date/time: {datetime.now().isoformat()}
"""

        user_prompt = f"User query: {user_query}"
        
        llm_response = await self._call_llm(user_prompt, system_prompt)
        
        # Try to parse the JSON response
        try:
            # Find JSON in the response (LLM might add extra text)
            start_idx = llm_response.find('{')
            end_idx = llm_response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != -1:
                json_str = llm_response[start_idx:end_idx]
                parsed_response = json.loads(json_str)
                return parsed_response
            else:
                # Fallback if no JSON found
                return {
                    "understanding": "Could not parse AI response",
                    "confidence": 0.1,
                    "action_plan": [],
                    "response_to_user": f"I'm having trouble understanding. The AI said: {llm_response}"
                }
                
        except json.JSONDecodeError as e:
            return {
                "understanding": "JSON parsing failed",
                "confidence": 0.1,
                "action_plan": [],
                "response_to_user": f"I understood your request but had trouble forming a response. Raw AI output: {llm_response}"
            }
    
    async def synthesize_results(self, user_query: str, action_results: List[Dict[str, Any]]) -> str:
        """
        ELI5: Take the results from various tools and create a nice response for the user
        """
        system_prompt = """You are Athena, a helpful AI assistant. You just executed some tools to help the user.
Your job is to take the tool results and create a natural, helpful response.

Be conversational and helpful. If there were errors, explain them kindly.
If results were successful, summarize them in a useful way."""

        results_summary = "Tool execution results:\n"
        for i, result in enumerate(action_results):
            results_summary += f"\nResult {i+1}:\n"
            results_summary += f"Server: {result.get('server', 'unknown')}\n"
            results_summary += f"Tool: {result.get('tool', 'unknown')}\n"
            results_summary += f"Success: {result.get('success', False)}\n"
            results_summary += f"Data: {json.dumps(result.get('result', {}), indent=2)}\n"
        
        user_prompt = f"""Original user query: {user_query}

{results_summary}

Please provide a natural response to the user based on these results."""

        response = await self._call_llm(user_prompt, system_prompt)
        return response
    
    def add_to_conversation_history(self, user_query: str, athena_response: str):
        """
        ELI5: Remember what we talked about so we can have better conversations
        """
        self.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "user": user_query,
            "athena": athena_response
        })
        
        # Keep only last 10 exchanges to manage memory
        if len(self.conversation_history) > 10:
            self.conversation_history = self.conversation_history[-10:]
    
    def get_conversation_context(self) -> str:
        """
        ELI5: Get a summary of recent conversation for context
        """
        if not self.conversation_history:
            return "No previous conversation."
        
        context = "Recent conversation:\n"
        for exchange in self.conversation_history[-3:]:  # Last 3 exchanges
            context += f"User: {exchange['user']}\n"
            context += f"Athena: {exchange['athena']}\n\n"
        
        return context

async def test_ai_brain():
    """
    ELI5: Test the AI brain to make sure it works
    """
    print("🧪 Testing Athena's AI brain...")
    
    try:
        brain = AthenaBrain()
        
        # Mock available tools for testing
        mock_tools = {
            "files": {
                "server_name": "athena-file-server",
                "tools": [
                    {
                        "name": "list_files",
                        "description": "List files in a directory with optional pattern matching",
                        "parameters": ["directory", "pattern"]
                    },
                    {
                        "name": "read_file",
                        "description": "Read the contents of a text file",
                        "parameters": ["path", "max_size"]
                    }
                ]
            }
        }
        
        # Test queries
        test_queries = [
            "show me all my files",
            "read the test.txt file",
            "what files do I have?",
            "can you help me find my documents?"
        ]
        
        for query in test_queries:
            print(f"\n🗣️ Testing query: '{query}'")
            result = await brain.understand_query(query, mock_tools)
            print(f"🧠 AI Understanding: {json.dumps(result, indent=2)}")
        
        print("\n✅ AI brain test complete!")
        return brain
        
    except Exception as e:
        print(f"❌ AI brain test failed: {e}")
        print("\nMake sure Ollama is running with: ollama serve")
        return None

if __name__ == "__main__":
    asyncio.run(test_ai_brain())