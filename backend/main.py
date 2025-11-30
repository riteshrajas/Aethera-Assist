"""
Aethera Assist - Main FastAPI Server
Hosts the multi-agent system with REST API endpoints
"""

import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime
import uvicorn
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import utilities
from utils.context import get_system_context, format_context_for_prompt

# Import agents (we'll create these next)
from agents.collector_agent import CollectorAgent
from agents.planner_agent import PlannerAgent
from agents.motivation_agent import MotivationAgent
from services.memory_service import MemoryService
from services.mcp_client_service import MCPClientService
import json

# Global instances
memory_service: Optional[MemoryService] = None
mcp_service: Optional[MCPClientService] = None
collector_agent: Optional[CollectorAgent] = None
planner_agent: Optional[PlannerAgent] = None
motivation_agent: Optional[MotivationAgent] = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and cleanup agents"""
    global memory_service, mcp_service, collector_agent, planner_agent, motivation_agent
    
    print("[*] Initializing Aethera Assist agents...")
    
    # Initialize services
    memory_service = MemoryService()
    await memory_service.initialize()  # Initialize database
    
    # Initialize MCP client service (optional, non-blocking)
    print("[*] Connecting to MCP servers...")
    try:
        mcp_service = MCPClientService()
        mcp_service.register_server("tasks", os.getenv("MCP_TASKS_URL", "http://127.0.0.1:8001/mcp"))
        mcp_service.register_server("schedule", os.getenv("MCP_SCHEDULE_URL", "http://127.0.0.1:8002/mcp"))
        
        # Try to connect with timeout, but don't fail startup if servers aren't available
        try:
            await asyncio.wait_for(mcp_service.connect_all(), timeout=5.0)
            print(f"[+] Connected to {len(mcp_service.connected_servers)} MCP servers with {len(mcp_service.tools)} tools")
        except asyncio.TimeoutError:
            print("[!] MCP connection timeout - continuing without MCP servers")
        except Exception as e:
            print(f"[-] MCP servers not available: {e}")
    except Exception as e:
        print(f"[-] MCP service setup failed: {e}")
        mcp_service = None
    
    # Initialize agents
    collector_agent = CollectorAgent(memory_service, mcp_service=mcp_service)
    planner_agent = PlannerAgent(memory_service, mcp_service=mcp_service)
    motivation_agent = MotivationAgent(memory_service, mcp_service=mcp_service)
    
    # Initialize agents
    await collector_agent.initialize()
    await planner_agent.initialize()
    await motivation_agent.initialize()
    
    print("[+] All agents initialized successfully!")
    
    yield
    
    print("[-] Shutting down agents...")
    if mcp_service:
        await mcp_service.cleanup()


# Create FastAPI app
app = FastAPI(
    title="Aethera Assist API",
    description="AI-powered student workflow and stress management system",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware - Allow all origins during development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins in development
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add explicit CORS headers as middleware (backup)
@app.middleware("http")
async def add_cors_headers(request, call_next):
    response = await call_next(request)
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    return response

print("[+] CORS configured to allow all origins")


# ==================== Data Models ====================

class Task(BaseModel):
    title: str
    description: Optional[str] = None
    due_date: Optional[str] = None
    source: str = "manual"
    priority: Optional[int] = None
    estimated_time: Optional[int] = None  # in minutes
    tags: List[str] = []


class ChatMessage(BaseModel):
    message: str
    agent: Optional[str] = None  # Which agent to talk to


class TaskResponse(BaseModel):
    id: str
    title: str
    description: Optional[str]
    due_date: Optional[str]
    priority: int
    estimated_time: Optional[int]
    source: str
    tags: List[str]
    created_at: str


# ==================== API Routes ====================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "Aethera Assist",
        "version": "1.0.0",
        "agents": {
            "collector": collector_agent is not None,
            "planner": planner_agent is not None,
            "motivation": motivation_agent is not None
        }
    }


@app.get("/test-cors")
async def test_cors():
    """Test CORS configuration"""
    return {
        "message": "CORS is working!",
        "cors_enabled": True,
        "timestamp": datetime.now().isoformat()
    }


@app.post("/api/tasks/add")
async def add_task(task: Task):
    """Add a new task to the system"""
    try:
        if not collector_agent:
            raise HTTPException(status_code=503, detail="Collector agent not initialized")
        
        result = await collector_agent.add_task(task.dict())
        return {"success": True, "task": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tasks")
async def get_tasks():
    """Get all tasks"""
    try:
        if not memory_service:
            raise HTTPException(status_code=503, detail="Memory service not initialized")
        
        tasks = await memory_service.get_all_tasks()
        return {"tasks": tasks}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/schedule")
async def get_schedule():
    """Get prioritized schedule"""
    try:
        if not planner_agent:
            raise HTTPException(status_code=503, detail="Planner agent not initialized")
        
        schedule = await planner_agent.generate_schedule()
        return {"schedule": schedule}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat")
async def chat(message: ChatMessage):
    """Chat with the agents"""
    try:
        # Get system context
        context = get_system_context()
        context_prompt = format_context_for_prompt(context)
        
        # Prepend context to user message
        enhanced_message = f"{context_prompt}\n\nUser: {message.message}"
        
        # Route to appropriate agent or use motivation agent as default
        if message.agent == "collector":
            response = await collector_agent.chat(enhanced_message)
        elif message.agent == "planner":
            response = await planner_agent.chat(enhanced_message)
        else:
            # Default to motivation agent for general chat
            if not motivation_agent:
                raise HTTPException(status_code=503, detail="Motivation agent not initialized")
            response = await motivation_agent.chat(enhanced_message)
        
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/insights")
async def get_insights():
    """Get productivity insights"""
    try:
        if not motivation_agent:
            raise HTTPException(status_code=503, detail="Motivation agent not initialized")
        
        insights = await motivation_agent.get_insights()
        return {"insights": insights}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/tasks/{task_id}")
async def delete_task(task_id: str):
    """Delete a task"""
    try:
        if not memory_service:
            raise HTTPException(status_code=503, detail="Memory service not initialized")
        
        await memory_service.delete_task(task_id)
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.put("/api/tasks/{task_id}/complete")
async def complete_task(task_id: str):
    """Mark a task as complete"""
    try:
        if not memory_service:
            raise HTTPException(status_code=503, detail="Memory service not initialized")
        
        await memory_service.complete_task(task_id)
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/mcp/tools")
async def get_mcp_tools():
    """Get all available MCP tools"""
    if not mcp_service:
        return {
            "tools": [],
            "resources": [],
            "status": "disconnected",
            "connected_servers": [],
            "available_servers": [],
        }
    
    return {
        "tools": mcp_service.tools,
        "resources": mcp_service.resources,
        "status": "connected" if mcp_service.connected_servers else "disconnected",
        "connected_servers": list(mcp_service.connected_servers),
        "available_servers": list(mcp_service.servers.keys()),
    }





# ==================== Main ====================

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")
    debug = os.getenv("DEBUG", "True").lower() == "true"
    
    print(f"""
    ╔═══════════════════════════════════════════╗
    ║     Aethera Assist - Backend Server      ║
    ║     ✨ Powered by Gemini 2.0 Flash ✨    ║
    ╚═══════════════════════════════════════════╝
    
    🌐 Server: http://{host}:{port}
    📚 Docs: http://{host}:{port}/docs
    🔧 Debug Mode: {debug}
    
    """)
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=debug,
        log_level="info"
    )
