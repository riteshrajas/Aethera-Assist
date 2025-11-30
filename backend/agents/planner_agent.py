"""
Planner Agent - Powered by Gemini 2.0 Flash
"""

from typing import Dict, Any, List
from agents.base_agent import AetheraAgent
from services.prioritization import PrioritizationEngine
import json

class PlannerAgent(AetheraAgent):
    """
    Planner Agent: Uses Gemini to reason about schedules and priorities
    """
    
    def __init__(self, memory_service, mcp_service=None):
        system_instruction = """
        You are the Planner Agent for Aethera Assist.
        Your goal is to help the student organize their time effectively.
        You are an expert in time management, productivity techniques (Pomodoro, Time Blocking), and prioritization.
        
        When asked to schedule, analyze the tasks and suggest a logical order.
        Consider:
        - Hard deadlines (must be done first)
        - Energy levels (hard tasks usually better earlier)
        - Grouping similar subjects
        """
        
        super().__init__("Planner", system_instruction, mcp_service=mcp_service)
        self.memory = memory_service
        self.heuristic_engine = PrioritizationEngine()
        
    async def generate_schedule(self, available_hours: int = 8) -> Dict[str, Any]:
        """Generate a schedule using Gemini's reasoning"""
        tasks = await self.memory.get_all_tasks()
        
        if not tasks:
            return {"scheduled_tasks": [], "message": "No tasks to schedule!"}
            
        # 1. Run heuristic prioritization first (as a baseline)
        prioritized = self.heuristic_engine.prioritize_tasks(tasks)
        
        # 2. Ask Gemini to refine the schedule
        task_list_str = json.dumps([{
            "id": t["id"],
            "title": t["title"], 
            "due": t.get("due_date"),
            "priority": t.get("priority"),
            "est_time": t.get("estimated_time")
        } for t in prioritized])
        
        prompt = f"""
        Here is a list of tasks for today:
        {task_list_str}
        
        Available time: {available_hours} hours.
        
        Please create an optimal schedule. 
        - Select tasks that fit within the time.
        - Order them logically (e.g., high priority first, or grouping subjects).
        - Add a short "reason" for why you chose this order.
        
        Return a JSON object with:
        - "scheduled_tasks": list of task IDs in order
        - "reasoning": string explaining the strategy
        """
        
        schema = {
            "type": "OBJECT",
            "properties": {
                "scheduled_tasks": {"type": "ARRAY", "items": {"type": "STRING"}},
                "reasoning": {"type": "STRING"}
            }
        }
        
        try:
            ai_response = await self.parse_input(prompt, schema)
            ordered_ids = ai_response.get("scheduled_tasks", [])
            reasoning = ai_response.get("reasoning", "Optimized based on priority.")
            
            # Reconstruct the full task objects in order
            final_schedule = []
            task_map = {t["id"]: t for t in tasks}
            
            total_minutes = 0
            for tid in ordered_ids:
                if tid in task_map:
                    task = task_map[tid]
                    final_schedule.append(task)
                    total_minutes += task.get("estimated_time", 30)
                    
            return {
                "scheduled_tasks": final_schedule,
                "total_scheduled_minutes": total_minutes,
                "utilization": round(total_minutes / (available_hours * 60) * 100, 1),
                "message": reasoning
            }
            
        except Exception as e:
            print(f"AI Scheduling failed, falling back to heuristics: {e}")
            # Fallback to heuristic schedule
            return self.heuristic_engine.generate_schedule(tasks, available_hours)

    async def chat(self, message: str) -> str:
        """Handle chat about scheduling"""
        tasks = await self.memory.get_all_tasks()
        
        context_prompt = f"""
        User: "{message}"
        
        Current Task List ({len(tasks)} tasks):
        {json.dumps([t["title"] for t in tasks])}
        
        Answer the user's question about their schedule or workload.
        """
        
        return await self.send_message(context_prompt)
