"""
Motivation Agent - Powered by Gemini 2.0 Flash
"""

from typing import Dict, Any, List
from agents.base_agent import AetheraAgent
import json

class MotivationAgent(AetheraAgent):
    """
    Motivation Agent: Uses Gemini to provide personalized encouragement and insights
    """
    
    def __init__(self, memory_service, mcp_service=None):
        system_instruction = """
        You are the Motivation Agent for Aethera Assist, a friendly and empathetic academic coach.
        Your goal is to keep the student motivated, manage their stress, and celebrate their wins.
        
        Style:
        - Use emojis but don't overdo it
        - Be encouraging but realistic
        - Focus on "growth mindset"
        - If the student seems stressed, suggest specific, short breaks
        - Reference their specific tasks and subjects when possible
        """
        
        super().__init__("Motivation", system_instruction, mcp_service=mcp_service)
        self.memory = memory_service
        
    async def get_insights(self) -> Dict[str, Any]:
        """Get AI-generated insights"""
        # Gather context
        stats = self.memory.get_stats()
        habits = await self.memory.get_habits()
        tasks = await self.memory.get_all_tasks()
        
        # Calculate basic metrics
        total_tasks = stats["active_tasks"] + stats["completed_tasks"]
        completion_rate = (stats["completed_tasks"] / total_tasks * 100) if total_tasks > 0 else 0
        
        # Generate personalized message using Gemini
        context_str = json.dumps({
            "active_tasks_count": stats["active_tasks"],
            "completed_today": len([t for t in habits.get("completion_times", []) if "today" in str(t)]), # Simplified
            "completion_rate": completion_rate,
            "recent_tasks": [t["title"] for t in tasks[:3]] # Top 3 tasks
        })
        
        prompt = f"""
        Generate a short, 2-sentence motivational insight based on this student's current state:
        {context_str}
        
        If they have many active tasks, focus on starting small.
        If they have high completion, celebrate it.
        """
        
        try:
            message = await self.send_message(prompt)
        except:
            message = "You're doing great! Keep taking it one step at a time. 🌟"
            
        return {
            "completion_rate": round(completion_rate, 1),
            "total_completed": stats["completed_tasks"],
            "active_tasks": stats["active_tasks"],
            "streak": self._calculate_streak(habits),
            "burnout_risk": "low", # Placeholder for AI analysis
            "message": message,
            "productivity_pattern": "consistent"
        }

    def _calculate_streak(self, habits):
        # Simple streak logic (same as before)
        return len(habits.get("completion_times", []))

    async def chat(self, message: str) -> str:
        """Handle chat with context"""
        # Inject current context into the chat
        tasks = await self.memory.get_all_tasks()
        task_summary = ", ".join([t["title"] for t in tasks[:5]])
        
        context_prompt = f"""
        User message: "{message}"
        
        Context:
        The user has {len(tasks)} active tasks, including: {task_summary}.
        """
        
        return await self.send_message(context_prompt)
