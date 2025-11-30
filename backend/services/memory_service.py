"""
Memory Service - Manages task storage and retrieval with SQLite persistence
"""

from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid
import json
import aiosqlite
import os

class MemoryService:
    """Manages task and session memory with SQLite persistence"""
    
    def __init__(self, db_path: str = "aethera.db"):
        self.db_path = db_path
        self.tasks: Dict[str, Dict[str, Any]] = {}
        self.completed_tasks: Dict[str, Dict[str, Any]] = {}
        self.habits: Dict[str, Any] = {
            "study_sessions": [],
            "completion_times": [],
            "productivity_patterns": {}
        }
        self.session_history: List[Dict[str, Any]] = []
        self._initialized = False
    
    async def initialize(self):
        """Initialize database and load existing tasks"""
        if self._initialized:
            return
            
        async with aiosqlite.connect(self.db_path) as db:
            # Create tasks table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    description TEXT,
                    due_date TEXT,
                    priority INTEGER DEFAULT 3,
                    estimated_time INTEGER,
                    source TEXT DEFAULT 'manual',
                    tags TEXT,
                    completed INTEGER DEFAULT 0,
                    created_at TEXT NOT NULL,
                    completed_at TEXT
                )
            """)
            await db.commit()
        
        # Load existing tasks into memory
        await self._load_tasks_from_db()
        self._initialized = True
    
    async def _load_tasks_from_db(self):
        """Load all tasks from database into memory"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            
            # Load active tasks
            async with db.execute("SELECT * FROM tasks WHERE completed = 0") as cursor:
                async for row in cursor:
                    task = dict(row)
                    task['tags'] = json.loads(task['tags']) if task['tags'] else []
                    task['completed'] = bool(task['completed'])
                    self.tasks[task['id']] = task
            
            # Load completed tasks
            async with db.execute("SELECT * FROM tasks WHERE completed = 1") as cursor:
                async for row in cursor:
                    task = dict(row)
                    task['tags'] = json.loads(task['tags']) if task['tags'] else []
                    task['completed'] = bool(task['completed'])
                    self.completed_tasks[task['id']] = task
    
    async def add_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Add a new task to memory and database"""
        if not self._initialized:
            await self.initialize()
            
        task_id = str(uuid.uuid4())
        task = {
            "id": task_id,
            "title": task_data.get("title", "Untitled Task"),
            "description": task_data.get("description"),
            "due_date": task_data.get("due_date"),
            "priority": task_data.get("priority", 3),
            "estimated_time": task_data.get("estimated_time", 60),
            "source": task_data.get("source", "manual"),
            "tags": task_data.get("tags", []),
            "completed": False,
            "created_at": datetime.now().isoformat()
        }
        
        # Save to database
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO tasks (id, title, description, due_date, priority, 
                                   estimated_time, source, tags, completed, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                task["id"], task["title"], task["description"], task["due_date"],
                task["priority"], task["estimated_time"], task["source"],
                json.dumps(task["tags"]), 0, task["created_at"]
            ))
            await db.commit()
        
        # Add to memory
        self.tasks[task_id] = task
        return task
    
    async def get_all_tasks(self) -> List[Dict[str, Any]]:
        """Get all active tasks"""
        if not self._initialized:
            await self.initialize()
        return list(self.tasks.values())
    
    async def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific task"""
        if not self._initialized:
            await self.initialize()
        return self.tasks.get(task_id)
    
    async def update_task(self, task_id: str, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Update a task"""
        if not self._initialized:
            await self.initialize()
            
        if task_id in self.tasks:
            self.tasks[task_id].update(updates)
            
            # Update in database
            task = self.tasks[task_id]
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    UPDATE tasks 
                    SET title=?, description=?, due_date=?, priority=?, 
                        estimated_time=?, tags=?
                    WHERE id=?
                """, (
                    task["title"], task["description"], task["due_date"],
                    task["priority"], task["estimated_time"],
                    json.dumps(task["tags"]), task_id
                ))
                await db.commit()
            
            return self.tasks[task_id]
        raise ValueError(f"Task {task_id} not found")
    
    async def delete_task(self, task_id: str):
        """Delete a task"""
        if not self._initialized:
            await self.initialize()
            
        if task_id in self.tasks:
            del self.tasks[task_id]
            
            # Delete from database
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("DELETE FROM tasks WHERE id=?", (task_id,))
                await db.commit()
    
    async def complete_task(self, task_id: str):
        """Mark a task as complete"""
        if not self._initialized:
            await self.initialize()
            
        if task_id in self.tasks:
            task = self.tasks[task_id]
            task["completed"] = True
            task["completed_at"] = datetime.now().isoformat()
            
            # Update in database
            async with aiosqlite.connect(self.db_path) as db:
                await db.execute("""
                    UPDATE tasks SET completed=1, completed_at=? WHERE id=?
                """, (task["completed_at"], task_id))
                await db.commit()
            
            # Move to completed tasks
            self.completed_tasks[task_id] = task
            del self.tasks[task_id]
            
            # Track completion for habit analysis
            self.habits["completion_times"].append({
                "task_id": task_id,
                "completed_at": task["completed_at"],
                "estimated_time": task.get("estimated_time"),
                "priority": task.get("priority")
            })
    
    async def get_habits(self) -> Dict[str, Any]:
        """Get habit tracking data"""
        return self.habits
    
    async def add_session_event(self, event: Dict[str, Any]):
        """Add an event to session history"""
        self.session_history.append({
            "timestamp": datetime.now().isoformat(),
            **event
        })
    
    async def get_session_history(self) -> List[Dict[str, Any]]:
        """Get session history"""
        return self.session_history
    
    async def clear_old_history(self, keep_last: int = 50):
        """Clear old session history to prevent memory bloat"""
        if len(self.session_history) > keep_last:
            self.session_history = self.session_history[-keep_last:]
    
    def get_stats(self) -> Dict[str, Any]:
        """Get memory statistics"""
        return {
            "active_tasks": len(self.tasks),
            "completed_tasks": len(self.completed_tasks),
            "session_events": len(self.session_history),
            "total_completions": len(self.habits["completion_times"])
        }
