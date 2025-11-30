"""
Prioritization Algorithm
Multi-factor scoring system for intelligent task ranking
"""

from typing import List, Dict, Any
from datetime import datetime, timedelta
import math


class PrioritizationEngine:
    """Intelligent task prioritization using multi-factor scoring"""
    
    def __init__(self):
        # Weights for different factors (sum to 1.0)
        self.weights = {
            "urgency": 0.35,      # How soon is it due?
            "importance": 0.25,   # User-defined priority
            "duration": 0.15,     # Estimated time to complete
            "dependencies": 0.10, # Blocking other tasks?
            "context": 0.15       # Historical patterns
        }
    
    def calculate_priority_score(self, task: Dict[str, Any], context: Dict[str, Any] = None) -> float:
        """
        Calculate a priority score (0-100) for a task
        Higher score = higher priority
        """
        if context is None:
            context = {}
        
        scores = {
            "urgency": self._score_urgency(task),
            "importance": self._score_importance(task),
            "duration": self._score_duration(task),
            "dependencies": self._score_dependencies(task, context),
            "context": self._score_context(task, context)
        }
        
        # Weighted sum
        total_score = sum(
            scores[factor] * self.weights[factor]
            for factor in self.weights
        )
        
        return round(total_score, 2)
    
    def _score_urgency(self, task: Dict[str, Any]) -> float:
        """Score based on deadline proximity (0-100)"""
        if not task.get("due_date"):
            return 30.0  # Default medium urgency
        
        try:
            due_date = datetime.fromisoformat(task["due_date"].replace('Z', '+00:00'))
            now = datetime.now(due_date.tzinfo) if due_date.tzinfo else datetime.now()
            time_until_due = (due_date - now).total_seconds() / 3600  # hours
            
            if time_until_due < 0:
                return 100.0  # Overdue!
            elif time_until_due < 24:
                return 95.0  # Due within 24 hours
            elif time_until_due < 48:
                return 85.0  # Due within 2 days
            elif time_until_due < 168:  # 1 week
                return 70.0
            elif time_until_due < 336:  # 2 weeks
                return 50.0
            else:
                return 30.0
        except:
            return 30.0
    
    def _score_importance(self, task: Dict[str, Any]) -> float:
        """Score based on user-defined priority (0-100)"""
        priority = task.get("priority", 3)  # Default to medium (3)
        
        # Map 1-5 scale to 0-100
        priority_map = {
            1: 20.0,   # Low
            2: 40.0,   # Medium-Low
            3: 60.0,   # Medium
            4: 80.0,   # Medium-High
            5: 100.0   # High
        }
        
        return priority_map.get(priority, 60.0)
    
    def _score_duration(self, task: Dict[str, Any]) -> float:
        """Score based on estimated time (0-100)"""
        # Favor shorter tasks to build momentum
        estimated_time = task.get("estimated_time", 60)  # minutes
        
        if estimated_time <= 15:
            return 90.0  # Quick wins
        elif estimated_time <= 30:
            return 75.0
        elif estimated_time <= 60:
            return 60.0
        elif estimated_time <= 120:
            return 45.0
        else:
            return 30.0  # Long tasks
    
    def _score_dependencies(self, task: Dict[str, Any], context: Dict[str, Any]) -> float:
        """Score based on whether other tasks depend on this (0-100)"""
        # Check if this task blocks others
        dependencies = task.get("dependencies", [])
        blocked_by = context.get("blocked_by", {}).get(task.get("id"), [])
        
        if len(blocked_by) > 2:
            return 100.0  # Blocking many tasks
        elif len(blocked_by) > 0:
            return 80.0   # Blocking some tasks
        elif len(dependencies) == 0:
            return 60.0   # No dependencies (can start anytime)
        else:
            return 40.0   # Has dependencies (might need to wait)
    
    def _score_context(self, task: Dict[str, Any], context: Dict[str, Any]) -> float:
        """Score based on historical patterns and context (0-100)"""
        # Check if similar tasks were completed successfully
        completion_rate = context.get("completion_rate", 0.7)
        tags = task.get("tags", [])
        
        # Boost score for task types the user completes well
        tag_performance = context.get("tag_performance", {})
        avg_performance = sum(tag_performance.get(tag, 0.7) for tag in tags) / max(len(tags), 1)
        
        return avg_performance * 100
    
    def prioritize_tasks(self, tasks: List[Dict[str, Any]], context: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Prioritize a list of tasks
        Returns tasks sorted by priority score (highest first)
        """
        if context is None:
            context = {}
        
        # Calculate scores
        for task in tasks:
            task["priority_score"] = self.calculate_priority_score(task, context)
        
        # Sort by score (descending)
        sorted_tasks = sorted(tasks, key=lambda t: t["priority_score"], reverse=True)
        
        return sorted_tasks
    
    def generate_schedule(self, tasks: List[Dict[str, Any]], available_hours: int = 8) -> Dict[str, Any]:
        """
        Generate a daily schedule from prioritized tasks
        """
        prioritized = self.prioritize_tasks(tasks)
        
        schedule = {
            "date": datetime.now().isoformat(),
            "total_available_minutes": available_hours * 60,
            "scheduled_tasks": [],
            "overflow_tasks": []
        }
        
        total_minutes = 0
        max_minutes = available_hours * 60
        
        for task in prioritized:
            estimated_time = task.get("estimated_time", 30)
            
            if total_minutes + estimated_time <= max_minutes:
                schedule["scheduled_tasks"].append(task)
                total_minutes += estimated_time
            else:
                schedule["overflow_tasks"].append(task)
        
        schedule["total_scheduled_minutes"] = total_minutes
        schedule["utilization"] = round((total_minutes / max_minutes) * 100, 1)
        
        return schedule
