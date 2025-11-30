"""
Collector Agent - Gathers tasks using Gemini 2.0 Flash
"""

from typing import Dict, Any, List
from datetime import datetime
from agents.base_agent import AetheraAgent
from google.genai import types

class CollectorAgent(AetheraAgent):
    """
    Collector Agent: Uses Gemini to parse natural language into structured tasks
    """
    
    def __init__(self, memory_service, mcp_service=None):
        system_instruction = """
        You are the Collector Agent for Aethera Assist.
        Your role is to gather tasks from the user and organize them.
        You should be helpful, efficient, and detail-oriented.
        When a user mentions a task, extract all relevant details like due dates, priorities, and subjects.
        """
        
        super().__init__("Collector", system_instruction, mcp_service=mcp_service)
        self.memory = memory_service
        self.sources = ["manual", "email", "calendar", "discord"]
        
    async def process_natural_language_task(self, user_input: str) -> Dict[str, Any]:
        """
        Parse natural language input into a structured task using Gemini
        """
        # Define the schema for a Task
        task_schema = {
            "type": "OBJECT",
            "properties": {
                "title": {"type": "STRING", "description": "A concise title for the task"},
                "description": {"type": "STRING", "description": "Additional details about the task"},
                "due_date": {"type": "STRING", "description": "ISO 8601 formatted due date (YYYY-MM-DDTHH:MM:SS) if mentioned"},
                "priority": {"type": "INTEGER", "description": "Priority from 1 (low) to 5 (high)"},
                "estimated_time": {"type": "INTEGER", "description": "Estimated time in minutes"},
                "tags": {
                    "type": "ARRAY", 
                    "items": {"type": "STRING"},
                    "description": "Relevant tags like subject (Math, History) or type (Exam, Project)"
                }
            },
            "required": ["title", "priority", "estimated_time"]
        }
        
        # Use the base agent's parser
        parsed_task = await self.parse_input(user_input, task_schema)
        
        # Add metadata
        parsed_task["source"] = "chat"
        parsed_task["created_at"] = datetime.now().isoformat()
        
        # Save to memory
        return await self.add_task(parsed_task)

    async def add_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Add a task to the system (legacy/direct method)"""
        # Ensure defaults
        if "priority" not in task_data:
            task_data["priority"] = 3
        if "estimated_time" not in task_data:
            task_data["estimated_time"] = 60
            
        # Store in memory
        task = await self.memory.add_task(task_data)
        
        # Log event
        await self.memory.add_session_event({
            "agent": self.name,
            "action": "task_collected",
            "task_id": task["id"],
            "source": task_data.get("source", "manual")
        })
        
        return task
    
    async def chat(self, message: str) -> str:
        """Handle chat messages"""
        # Check if the user is trying to add a task
        if any(word in message.lower() for word in ["add", "create", "remind", "have to", "need to"]):
            try:
                task = await self.process_natural_language_task(message)
                return f"✅ I've added **'{task['title']}'** to your list!\n\n📅 Due: {task.get('due_date', 'No date')}\n⚡ Priority: {task['priority']}/5\n⏱️ Est: {task['estimated_time']} min"
            except Exception as e:
                return f"I tried to add that task but got confused. Could you try again? (Error: {str(e)})"
        
        # Otherwise, just chat normally
        return await self.send_message(message)
