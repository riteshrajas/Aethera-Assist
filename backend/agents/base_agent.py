"""
LLM Service & Base Agent
Wraps the Google Gen AI SDK to provide agentic capabilities
"""

import os
from typing import List, Dict, Any, Optional, Callable
from google import genai
from google.genai import types
from dotenv import load_dotenv
import json
import inspect

load_dotenv()

class AetheraAgent:
    """
    Base class for Aethera agents using Gemini 2.0 Flash
    Supports tool use (function calling) and memory management
    Can call external MCP tools via mcp_service
    """
    
    def __init__(self, name: str, system_instruction: str, tools: List[Callable] = None, mcp_service=None):
        self.name = name
        self.system_instruction = system_instruction
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.mcp_service = mcp_service
        
        if not self.api_key:
            print(f"⚠️ Warning: GEMINI_API_KEY not found for {name}")
            
        self.client = genai.Client(api_key=self.api_key)
        self.model = "gemini-2.0-flash"
        
        # Configure tools
        self.tools = tools or []
        self.tool_config = None
        
        # Initialize chat
        self.chat_session = None
        
    async def initialize(self):
        """Initialize the agent, including MCP tools if available"""
        # Add MCP tools if service is available
        if self.mcp_service:
            mcp_tools = await self.mcp_service.get_all_tools()
            
            if mcp_tools:
                # Add generic MCP tool caller
                mcp_tool_decl = {
                    "name": "call_mcp_tool",
                    "description": "Call an external tool from MCP servers (tasks, schedule, etc.)",
                    "parameters": {
                        "type": "OBJECT",
                        "properties": {
                            "server": {"type": "STRING", "description": "Server name (tasks, schedule)"},
                            "tool": {"type": "STRING", "description": "Tool name to call"},
                            "args": {"type": "OBJECT", "description": "Tool arguments"},
                        },
                        "required": ["server", "tool"],
                    }
                }
                self.tools.append(mcp_tool_decl)
                
                # Update system instruction with available tools
                tools_desc = "\n".join([f"- {t['server']}/{t['name']}: {t['description']}" for t in mcp_tools[:5]])
                self.system_instruction += f"\n\nAvailable MCP Tools:\n{tools_desc}\nYou can call these using the call_mcp_tool function."
        
        # Set up local tools config
        if self.tools:
            declarations = [t for t in self.tools if isinstance(t, dict)]
            if declarations:
                self.tool_config = types.Tool(function_declarations=declarations)

        self._init_chat()
        
    def _init_chat(self):
        """Initialize or reset chat session"""
        # Prepare tools for config
        config_tools = None
        
        if self.tools:
            # If we have a tool_config (from declarations), use it
            if self.tool_config:
                config_tools = [self.tool_config]
            # If we have raw functions and no config yet, pass them directly
            elif all(callable(t) for t in self.tools):
                config_tools = self.tools
        
        self.chat_session = self.client.chats.create(
            model=self.model,
            config=types.GenerateContentConfig(
                system_instruction=self.system_instruction,
                tools=config_tools,
                temperature=0.7,
            )
        )
        
    async def send_message(self, message: str) -> str:
        """Send a message to the agent and get a response, with MCP tool support"""
        try:
            response = self.chat_session.send_message(message)
            
            # Handle tool calls
            while response.function_calls:
                for call in response.function_calls:
                    if call.name == "call_mcp_tool" and self.mcp_service:
                        args = call.args
                        server = args.get("server")
                        tool = args.get("tool")
                        tool_args = args.get("args", {})
                        
                        print(f"🛠️ {self.name} calling MCP tool: {server}/{tool}")
                        
                        try:
                            result = await self.mcp_service.call_tool(server, tool, tool_args)
                            
                            # Send result back to model
                            response = self.chat_session.send_message(
                                types.Part.from_function_response(
                                    name="call_mcp_tool",
                                    response={"result": result},
                                )
                            )
                        except Exception as e:
                            print(f"❌ MCP tool failed: {e}")
                            response = self.chat_session.send_message(
                                types.Part.from_function_response(
                                    name="call_mcp_tool",
                                    response={"error": str(e)},
                                )
                            )
                    else:
                        # Handle other tools if needed
                        pass
            
            return response.text
        except Exception as e:
            print(f"Error in {self.name}: {e}")
            return f"I encountered an error: {str(e)}"
            
    async def parse_input(self, user_input: str, output_schema: Dict[str, Any]) -> Dict[str, Any]:
        """
        Use the model to parse natural language into structured JSON
        """
        prompt = f"""
        Analyze the following input and extract information according to the JSON schema.
        Input: "{user_input}"
        
        Return ONLY the JSON object.
        """
        
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=output_schema
                )
            )
            return json.loads(response.text)
        except Exception as e:
            print(f"Parsing error in {self.name}: {e}")
            return {}

