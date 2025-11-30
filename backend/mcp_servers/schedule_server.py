"""
MCP Schedule Server - Exposes scheduling and planning tools
Run: uvicorn schedule_server:app --host 127.0.0.1 --port 8002
"""

from mcp.server.fastmcp import FastMCP, Context
from mcp.server.session import ServerSession
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime, timedelta
import json

# Initialize FastMCP server - stateless with JSON responses
mcp = FastMCP(
    "Aethera Schedule Server",
    instructions="Provides scheduling and planning tools for the Aethera Assist system",
    stateless_http=True,
    json_response=True,
)


# ==================== Data Models ====================

class ScheduledTask(BaseModel):
    """A task scheduled for a specific time slot"""
    task_id: str = Field(description="Reference to task")
    title: str = Field(description="Task title")
    start_time: str = Field(description="ISO 8601 start time")
    duration_minutes: int = Field(description="Duration in minutes")
    priority: int = Field(ge=1, le=5)
    estimated_break_after: int = Field(default=15, description="Suggested break in minutes")


class DailySchedule(BaseModel):
    """Daily schedule with tasks and free time"""
    date: str = Field(description="ISO 8601 date")
    tasks: List[ScheduledTask] = Field(description="Scheduled tasks")
    total_scheduled_minutes: int
    total_available_minutes: int
    utilization_percent: float
    free_slots: List[dict] = Field(description="Available time slots")


class FocusSession(BaseModel):
    """Focus session configuration"""
    technique: str = Field(description="Technique name: pomodoro, timeblocking, etc.")
    work_duration: int = Field(description="Work period in minutes")
    break_duration: int = Field(description="Break period in minutes")
    sessions_per_cycle: int = Field(default=4)
    long_break: int = Field(default=30, description="Long break after cycle")


# ==================== Tools ====================

@mcp.tool()
def generate_daily_schedule(
    date: Optional[str] = None,
    available_hours: int = 8,
    ctx: Context[ServerSession, None] = None,
) -> DailySchedule:
    """
    Generate an optimized daily schedule.
    
    Args:
        date: ISO 8601 date (defaults to today)
        available_hours: Hours available for work
    
    Returns:
        Daily schedule with tasks organized by priority
    """
    if not date:
        date = datetime.now().isoformat()[:10]
    
    # Mock scheduled tasks (in production, get from tasks database)
    scheduled = [
        ScheduledTask(
            task_id="task-1",
            title="Math Assignment",
            start_time=f"{date}T09:00:00",
            duration_minutes=120,
            priority=4,
        ),
        ScheduledTask(
            task_id="task-2",
            title="Physics Project",
            start_time=f"{date}T14:00:00",
            duration_minutes=180,
            priority=5,
        ),
    ]
    
    total_scheduled = sum(t.duration_minutes for t in scheduled)
    available_minutes = available_hours * 60
    utilization = round(total_scheduled / available_minutes * 100, 1)
    
    # Calculate free slots
    free_slots = [
        {"start": f"{date}T12:00:00", "end": f"{date}T14:00:00", "duration_minutes": 120},
        {"start": f"{date}T17:00:00", "end": f"{date}T18:00:00", "duration_minutes": 60},
    ]
    
    return DailySchedule(
        date=date,
        tasks=scheduled,
        total_scheduled_minutes=total_scheduled,
        total_available_minutes=available_minutes,
        utilization_percent=utilization,
        free_slots=free_slots,
    )


@mcp.tool()
def suggest_focus_session(
    task_duration_minutes: int,
    technique: str = "pomodoro",
    ctx: Context[ServerSession, None] = None,
) -> FocusSession:
    """
    Suggest a focus session configuration for a task.
    
    Args:
        task_duration_minutes: How long the task will take
        technique: Focus technique to use (pomodoro, timeblocking, etc.)
    
    Returns:
        Recommended focus session configuration
    """
    if technique == "pomodoro":
        # 25 min work + 5 min break
        return FocusSession(
            technique="pomodoro",
            work_duration=25,
            break_duration=5,
            sessions_per_cycle=4,
            long_break=30,
        )
    elif technique == "timeblocking":
        # Adaptive based on task duration
        work_block = max(45, min(90, task_duration_minutes // 2))
        return FocusSession(
            technique="timeblocking",
            work_duration=work_block,
            break_duration=15,
            sessions_per_cycle=3,
            long_break=45,
        )
    else:
        return FocusSession(
            technique="custom",
            work_duration=50,
            break_duration=10,
            sessions_per_cycle=4,
            long_break=30,
        )


@mcp.tool()
def reorder_tasks(
    priorities: List[str],
    ctx: Context[ServerSession, None] = None,
) -> dict:
    """
    Reorder tasks based on new priority order.
    
    Args:
        priorities: List of task IDs in new order
    
    Returns:
        Reordering result
    """
    return {
        "status": "success",
        "reordered_tasks": priorities,
        "message": f"Reordered {len(priorities)} tasks",
    }


@mcp.tool()
async def get_productivity_insights(
    days: int = 7,
    ctx: Context[ServerSession, None] = None,
) -> dict:
    """
    Get productivity insights over a period.
    
    Args:
        days: Number of days to analyze (default: 7)
    
    Returns:
        Productivity metrics and insights
    """
    await ctx.info(f"Analyzing productivity over {days} days...")
    
    return {
        "period_days": days,
        "average_daily_completion": 5,
        "peak_productivity_hour": "10:00",
        "peak_productivity_day": "Wednesday",
        "total_tasks_completed": 35,
        "average_task_duration": 45,
        "completion_consistency": 0.87,
        "recommendations": [
            "You're most productive in the morning - schedule difficult tasks then",
            "Consider longer breaks after 2 hours of work",
            "Wednesday is your best day - reserve important deadlines for other days",
        ],
    }


@mcp.tool()
def adjust_schedule(
    task_id: str,
    new_time: str,
    duration_minutes: Optional[int] = None,
    ctx: Context[ServerSession, None] = None,
) -> dict:
    """
    Adjust a task's scheduled time.
    
    Args:
        task_id: Task to reschedule
        new_time: ISO 8601 new start time
        duration_minutes: Optional new duration
    
    Returns:
        Adjustment result
    """
    return {
        "status": "success",
        "task_id": task_id,
        "new_time": new_time,
        "duration_minutes": duration_minutes,
        "message": f"Task {task_id} rescheduled",
    }


@mcp.tool()
async def detect_scheduling_conflicts(
    ctx: Context[ServerSession, None] = None,
) -> dict:
    """
    Detect scheduling conflicts and resource constraints.
    
    Returns:
        List of conflicts or empty if none
    """
    await ctx.info("Checking for scheduling conflicts...")
    
    return {
        "conflicts": [],
        "status": "optimal",
        "message": "No scheduling conflicts detected",
    }


# ==================== Resources ====================

@mcp.resource("schedule://today")
def get_todays_schedule() -> str:
    """Get today's schedule as a formatted resource"""
    today = datetime.now().isoformat()[:10]
    schedule = generate_daily_schedule(date=today, available_hours=8)
    
    lines = [f"Schedule for {schedule.date}"]
    lines.append(f"Utilization: {schedule.utilization_percent}%")
    lines.append("")
    lines.append("Tasks:")
    
    for task in schedule.tasks:
        lines.append(f"  • {task.start_time.split('T')[1]} - {task.title} ({task.duration_minutes} min)")
    
    return "\n".join(lines)


@mcp.resource("schedule://week")
def get_weekly_overview() -> str:
    """Get weekly schedule overview as a resource"""
    lines = ["Weekly Schedule Overview"]
    lines.append("=" * 40)
    
    for i in range(7):
        date = (datetime.now() + timedelta(days=i)).isoformat()[:10]
        schedule = generate_daily_schedule(date=date)
        lines.append(f"\n{date}: {schedule.utilization_percent}% utilized ({schedule.total_scheduled_minutes} min)")
    
    return "\n".join(lines)


@mcp.resource("focus://techniques")
def get_focus_techniques() -> str:
    """Get available focus techniques as a resource"""
    techniques = """
Available Focus Techniques
==========================

1. Pomodoro
   - 25 min focused work
   - 5 min break
   - Long break: 30 min after 4 cycles
   - Best for: Variety of tasks, habit building

2. Time Blocking
   - 45-90 min focused work blocks
   - 15 min breaks
   - Better for: Deep work, complex tasks
   
3. Flow State
   - Uninterrupted 90+ min sessions
   - 20 min break after
   - Best for: Creative work, coding

4. Ultradian Rhythms
   - 90 min high energy
   - 20 min recovery
   - Based on natural energy cycles
    """.strip()
    
    return techniques


# ==================== Run Server ====================

if __name__ == "__main__":
    import uvicorn
    
    print("""
    ╔════════════════════════════════════════╗
    ║   Aethera MCP Schedule Server          ║
    ║   Streamable HTTP Transport (Stateless)║
    ╚════════════════════════════════════════╝
    
    🚀 Server running at: http://127.0.0.1:8002/mcp
    📊 Connect from backend at: http://127.0.0.1:8002/mcp
    
    Tools available:
    • generate_daily_schedule
    • suggest_focus_session
    • reorder_tasks
    • get_productivity_insights
    • adjust_schedule
    • detect_scheduling_conflicts
    
    Resources available:
    • schedule://today
    • schedule://week
    • focus://techniques
    """)
    
    mcp.run(transport="streamable-http", port=8002)
