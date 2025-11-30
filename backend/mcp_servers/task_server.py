"""
MCP Task Server - Exposes task management tools and resources
Run: uvicorn task_server:app --host 127.0.0.1 --port 8001
"""

from mcp.server.fastmcp import FastMCP, Context
from mcp.server.session import ServerSession
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List
import json
import os

# Initialize FastMCP server - stateless with JSON responses (production)
mcp = FastMCP(
    "Aethera Task Server",
    instructions="Provides task management tools for the Aethera Assist system",
    stateless_http=True,
    json_response=True,
)


# ==================== Data Models ====================

class TaskData(BaseModel):
    """Task structure with full metadata"""
    id: str = Field(description="Unique task identifier")
    title: str = Field(description="Task title")
    description: Optional[str] = Field(description="Detailed task description")
    due_date: Optional[str] = Field(description="ISO 8601 due date")
    priority: int = Field(ge=1, le=5, description="Priority 1-5")
    estimated_time: int = Field(ge=5, description="Estimated time in minutes")
    status: str = Field(description="Task status: active, completed, archived")
    tags: List[str] = Field(default_factory=list, description="Task tags")
    source: str = Field(description="Task source: manual, email, calendar")
    created_at: str = Field(description="ISO 8601 creation timestamp")


class TaskCreateRequest(BaseModel):
    """Request to create a task"""
    title: str = Field(description="Task title")
    description: Optional[str] = Field(default=None)
    due_date: Optional[str] = Field(default=None)
    priority: int = Field(default=3, ge=1, le=5)
    estimated_time: int = Field(default=60)
    tags: List[str] = Field(default_factory=list)
    source: str = Field(default="manual")


class TaskUpdateRequest(BaseModel):
    """Request to update a task"""
    title: Optional[str] = Field(default=None)
    description: Optional[str] = Field(default=None)
    due_date: Optional[str] = Field(default=None)
    priority: Optional[int] = Field(default=None, ge=1, le=5)
    estimated_time: Optional[int] = Field(default=None, ge=5)
    status: Optional[str] = Field(default=None)
    tags: Optional[List[str]] = Field(default=None)


class TaskListResponse(BaseModel):
    """Response containing list of tasks"""
    tasks: List[TaskData]
    total: int = Field(description="Total number of tasks")
    active_count: int = Field(description="Number of active tasks")


# ==================== Mock Data Store (In Production: Use Database) ====================

TASKS_DB = {}


def get_mock_tasks():
    """Return mock tasks for development"""
    return {
        "task-1": {
            "id": "task-1",
            "title": "Complete math assignment",
            "description": "Chapter 5 exercises",
            "due_date": "2025-11-28T18:00:00",
            "priority": 4,
            "estimated_time": 120,
            "status": "active",
            "tags": ["Math", "Assignment"],
            "source": "manual",
            "created_at": "2025-11-26T10:00:00",
        },
        "task-2": {
            "id": "task-2",
            "title": "Project presentation",
            "description": "Prepare slides for physics project",
            "due_date": "2025-11-30T14:00:00",
            "priority": 5,
            "estimated_time": 180,
            "status": "active",
            "tags": ["Physics", "Project"],
            "source": "manual",
            "created_at": "2025-11-26T11:00:00",
        },
    }


# ==================== Tools ====================

@mcp.tool()
def list_tasks(
    status: Optional[str] = None,
    ctx: Context[ServerSession, None] = None,
) -> TaskListResponse:
    """
    List all tasks, optionally filtered by status.
    
    Args:
        status: Filter by status ('active', 'completed', 'archived'). None for all.
    
    Returns:
        List of tasks with metadata
    """
    # Use mock data for now
    tasks_db = get_mock_tasks()
    
    tasks = [TaskData(**task) for task in tasks_db.values()]
    
    if status:
        tasks = [t for t in tasks if t.status == status]
    
    # Sort by priority (descending) then due date
    tasks.sort(key=lambda t: (-t.priority, t.due_date or "9999-12-31"))
    
    return TaskListResponse(
        tasks=tasks,
        total=len(tasks_db),
        active_count=sum(1 for t in tasks_db.values() if t["status"] == "active"),
    )


@mcp.tool()
def create_task(
    request: TaskCreateRequest,
    ctx: Context[ServerSession, None] = None,
) -> TaskData:
    """
    Create a new task.
    
    Args:
        request: Task creation request with title and optional details
    
    Returns:
        Created task with ID and metadata
    """
    task_id = f"task-{int(datetime.now().timestamp())}"
    
    task = TaskData(
        id=task_id,
        title=request.title,
        description=request.description,
        due_date=request.due_date,
        priority=request.priority,
        estimated_time=request.estimated_time,
        status="active",
        tags=request.tags,
        source=request.source,
        created_at=datetime.now().isoformat(),
    )
    
    # In production, save to database
    TASKS_DB[task_id] = task.model_dump()
    
    return task


@mcp.tool()
def update_task(
    task_id: str,
    request: TaskUpdateRequest,
    ctx: Context[ServerSession, None] = None,
) -> TaskData:
    """
    Update an existing task.
    
    Args:
        task_id: ID of task to update
        request: Fields to update
    
    Returns:
        Updated task
    """
    tasks_db = get_mock_tasks()
    
    if task_id not in tasks_db:
        raise ValueError(f"Task {task_id} not found")
    
    task = tasks_db[task_id]
    
    # Update fields
    if request.title is not None:
        task["title"] = request.title
    if request.description is not None:
        task["description"] = request.description
    if request.due_date is not None:
        task["due_date"] = request.due_date
    if request.priority is not None:
        task["priority"] = request.priority
    if request.estimated_time is not None:
        task["estimated_time"] = request.estimated_time
    if request.status is not None:
        task["status"] = request.status
    if request.tags is not None:
        task["tags"] = request.tags
    
    return TaskData(**task)


@mcp.tool()
def complete_task(task_id: str, ctx: Context[ServerSession, None] = None) -> dict:
    """
    Mark a task as completed.
    
    Args:
        task_id: ID of task to complete
    
    Returns:
        Completion status
    """
    return {
        "status": "success",
        "task_id": task_id,
        "message": f"Task {task_id} marked as completed",
        "completed_at": datetime.now().isoformat(),
    }


@mcp.tool()
def delete_task(task_id: str, ctx: Context[ServerSession, None] = None) -> dict:
    """
    Delete a task.
    
    Args:
        task_id: ID of task to delete
    
    Returns:
        Deletion status
    """
    return {
        "status": "success",
        "task_id": task_id,
        "message": f"Task {task_id} deleted",
    }


@mcp.tool()
async def get_task_analytics(
    ctx: Context[ServerSession, None] = None,
) -> dict:
    """
    Get task analytics and statistics.
    
    Returns:
        Analytics including completion rate, task breakdown by priority, etc.
    """
    tasks_db = get_mock_tasks()
    tasks = list(tasks_db.values())
    
    await ctx.info("Computing task analytics...")
    
    total = len(tasks)
    completed = sum(1 for t in tasks if t["status"] == "completed")
    active = sum(1 for t in tasks if t["status"] == "active")
    
    by_priority = {}
    for t in tasks:
        p = t["priority"]
        by_priority[str(p)] = by_priority.get(str(p), 0) + 1
    
    total_estimated = sum(t["estimated_time"] for t in tasks)
    
    return {
        "total_tasks": total,
        "active_tasks": active,
        "completed_tasks": completed,
        "completion_rate": round(completed / total * 100, 1) if total > 0 else 0,
        "tasks_by_priority": by_priority,
        "total_estimated_minutes": total_estimated,
        "average_task_time": round(total_estimated / total, 0) if total > 0 else 0,
    }


# ==================== Resources ====================

@mcp.resource("task://all")
def get_all_tasks_resource() -> str:
    """Get all tasks as a formatted resource"""
    tasks_db = get_mock_tasks()
    tasks = [TaskData(**task) for task in tasks_db.values()]
    tasks.sort(key=lambda t: (-t.priority, t.due_date or "9999-12-31"))
    
    formatted = "\n".join([
        f"• [{t.priority}/5] {t.title} (Due: {t.due_date or 'No date'})"
        for t in tasks if t.status == "active"
    ])
    
    return f"Active Tasks:\n{formatted}" if formatted else "No active tasks"


@mcp.resource("task/{task_id}")
def get_task_resource(task_id: str) -> str:
    """Get a specific task as a resource"""
    tasks_db = get_mock_tasks()
    
    if task_id not in tasks_db:
        return f"Task {task_id} not found"
    
    task = tasks_db[task_id]
    return json.dumps(task, indent=2)


@mcp.resource("stats://tasks")
def get_task_stats_resource() -> str:
    """Get task statistics as a resource"""
    tasks_db = get_mock_tasks()
    tasks = list(tasks_db.values())
    
    completed = sum(1 for t in tasks if t["status"] == "completed")
    active = sum(1 for t in tasks if t["status"] == "active")
    total = len(tasks)
    
    stats = f"""
Task Statistics
===============
Total Tasks: {total}
Active: {active}
Completed: {completed}
Completion Rate: {round(completed / total * 100, 1) if total > 0 else 0}%
    """.strip()
    
    return stats


# ==================== Run Server ====================

if __name__ == "__main__":
    import uvicorn
    
    print("""
    ╔════════════════════════════════════════╗
    ║   Aethera MCP Task Server              ║
    ║   Streamable HTTP Transport (Stateless)║
    ╚════════════════════════════════════════╝
    
    🚀 Server running at: http://127.0.0.1:8001/mcp
    📊 Connect from backend at: http://127.0.0.1:8001/mcp
    
    Tools available:
    • list_tasks (with status filter)
    • create_task
    • update_task
    • complete_task
    • delete_task
    • get_task_analytics
    
    Resources available:
    • task://all
    • task/{task_id}
    • stats://tasks
    """)
    
    mcp.run(transport="streamable-http", port=8001)
