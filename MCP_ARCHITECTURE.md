# Aethera Assist - MCP Server Architecture

Production-ready Model Context Protocol (MCP) implementation with stateless HTTP transport.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    Frontend (React)                             │
└──────────────────────────────┬──────────────────────────────────┘
                               │ HTTP
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│            Backend API (FastAPI) - Port 8000                    │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Agents (Collector, Planner, Motivation)               │  │
│  │  - Memory Service (SQLite)                             │  │
│  │  - MCP Client Service                                  │  │
│  └──────────────────────────────────────────────────────────┘  │
└──────┬──────────────────────────────────────────────────────────┘
       │ Streamable HTTP (Production-Ready)
       │
       ├──────────────────────────────────────────────────────┐
       │                                                      │
       ▼                                                      ▼
┌─────────────────────────────┐               ┌────────────────────────┐
│  MCP Task Server            │               │ MCP Schedule Server   │
│  Port: 8001                 │               │ Port: 8002            │
│                             │               │                       │
│  Tools:                     │               │  Tools:               │
│  • list_tasks              │               │  • generate_schedule  │
│  • create_task             │               │  • suggest_focus      │
│  • update_task             │               │  • get_insights       │
│  • complete_task           │               │  • adjust_schedule    │
│  • delete_task             │               │  • detect_conflicts   │
│  • get_analytics           │               │                       │
│                             │               │  Resources:           │
│  Resources:                 │               │  • schedule://today   │
│  • task://all              │               │  • focus://techniques │
│  • task/{id}               │               │                       │
│  • stats://tasks           │               │                       │
└─────────────────────────────┘               └────────────────────────┘
```

## Getting Started

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Start All Servers (Recommended)

From the project root:

```bash
python start_all_servers.py
```

This starts:
- MCP Task Server (8001)
- MCP Schedule Server (8002)
- Backend API (8000)

### 3. Start Servers Individually

**Task Server:**
```bash
cd backend
python -m uvicorn mcp_servers.task_server:mcp --host 127.0.0.1 --port 8001
```

**Schedule Server:**
```bash
cd backend
python -m uvicorn mcp_servers.schedule_server:mcp --host 127.0.0.1 --port 8002
```

**Backend:**
```bash
cd backend
python main.py
```

## API Endpoints

### Backend API
- `GET /` - Health check
- `POST /api/chat` - Chat with agents
- `GET /api/tasks` - Get all tasks
- `POST /api/tasks/add` - Add new task
- `GET /api/mcp/tools` - Get available MCP tools
- `GET /api/insights` - Get insights
- `GET /docs` - Swagger API documentation

### MCP Servers

**Task Server (8001/mcp):**
```bash
# List all tools
curl http://127.0.0.1:8001/mcp

# Call a tool
curl -X POST http://127.0.0.1:8001/mcp \
  -H "Content-Type: application/json" \
  -d '{"method":"tools/call","params":{"name":"list_tasks","arguments":{}}}'
```

**Schedule Server (8002/mcp):**
```bash
curl http://127.0.0.1:8002/mcp
```

## Features

### Task Server

**Tools:**
- `list_tasks` - Filter and retrieve tasks
- `create_task` - Add new task with metadata
- `update_task` - Modify task properties
- `complete_task` - Mark task as done
- `delete_task` - Remove task
- `get_task_analytics` - Completion stats and insights

**Resources:**
- `task://all` - All active tasks
- `task/{id}` - Specific task details
- `stats://tasks` - Task statistics

### Schedule Server

**Tools:**
- `generate_daily_schedule` - Create optimized daily schedule
- `suggest_focus_session` - Recommend focus technique (Pomodoro, Time Blocking)
- `reorder_tasks` - Reorder tasks by priority
- `get_productivity_insights` - Analyze productivity patterns
- `adjust_schedule` - Reschedule tasks
- `detect_scheduling_conflicts` - Check for conflicts

**Resources:**
- `schedule://today` - Today's schedule
- `schedule://week` - Weekly overview
- `focus://techniques` - Available focus techniques

## Configuration

### Environment Variables

```bash
# .env
GEMINI_API_KEY=your_api_key
PORT=8000
HOST=0.0.0.0
DEBUG=True

# MCP Server URLs (optional - defaults shown)
MCP_TASKS_URL=http://127.0.0.1:8001/mcp
MCP_SCHEDULE_URL=http://127.0.0.1:8002/mcp
```

### Server Configuration

Both MCP servers are configured for **production**:
- **Transport:** Streamable HTTP (stateless)
- **Mode:** Stateless (no session persistence needed)
- **Response Format:** JSON
- **Scalability:** Can be deployed to multiple instances behind a load balancer

## Best Practices

### 1. Error Handling
The system gracefully degrades if MCP servers are unavailable:
- Agents continue to work with local memory only
- Tools become unavailable in UI
- Chat functionality remains operational

### 2. Performance
- **Stateless Design:** Each request is independent - enables horizontal scaling
- **Async/Await:** All I/O operations are non-blocking
- **Type Validation:** Pydantic models validate all inputs/outputs
- **Structured Output:** Tools return typed responses for better LLM understanding

### 3. Security
- No session tokens stored server-side
- Input validation via Pydantic schemas
- Each request is independently authenticated
- No cross-request state pollution

## Development vs Production

### Development
```bash
python start_all_servers.py
```
- Auto-reload enabled on backend
- Mock data in MCP servers
- Verbose logging

### Production
```bash
# Use a process manager like supervisor or systemd

# Task Server
uvicorn mcp_servers.task_server:mcp \
  --host 0.0.0.0 --port 8001 \
  --workers 4

# Schedule Server  
uvicorn mcp_servers.schedule_server:mcp \
  --host 0.0.0.0 --port 8002 \
  --workers 4

# Backend
uvicorn main:app \
  --host 0.0.0.0 --port 8000 \
  --workers 4
```

## Testing

### Test MCP Tools

```bash
# In Python
import asyncio
from services.mcp_client_service import initialize_mcp_service

async def test():
    service = await initialize_mcp_service()
    tools = await service.get_all_tools()
    print(f"Available tools: {[t['name'] for t in tools]}")

asyncio.run(test())
```

### Test Agent Integration

```bash
# Chat endpoint
curl -X POST http://127.0.0.1:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Create a task for math homework"}'
```

## Troubleshooting

### MCP Servers Won't Connect

```bash
# Check if servers are running
curl http://127.0.0.1:8001/mcp
curl http://127.0.0.1:8002/mcp

# Check logs
tail -f backend/logs/*.log

# Restart servers
python start_all_servers.py
```

### Backend Can't Connect to MCP

```bash
# Check environment variables
echo $MCP_TASKS_URL
echo $MCP_SCHEDULE_URL

# Update .env with correct URLs
MCP_TASKS_URL=http://127.0.0.1:8001/mcp
MCP_SCHEDULE_URL=http://127.0.0.1:8002/mcp
```

### High Memory Usage

- Stateless servers shouldn't accumulate memory
- Check for unclosed database connections
- Monitor with: `ps aux | grep python`

## Architecture Decisions

### Why Streamable HTTP?
- ✅ Production-ready and scalable
- ✅ Works with load balancers
- ✅ No session affinity needed
- ✅ Easy to deploy across regions
- ✅ Integrates seamlessly with Kubernetes/Docker

### Why Multiple Servers?
- **Separation of Concerns:** Task logic separate from scheduling
- **Independent Scaling:** Scale each server based on load
- **Easier Maintenance:** Update individual services without downtime
- **Better Testability:** Test each service independently

### Why Structured Output?
- **Type Safety:** Guaranteed response format
- **LLM Understanding:** Models understand schema better
- **Client Parsing:** Frontend can rely on known structure
- **Validation:** Automatic error detection

## Next Steps

1. **Database Integration**
   - Replace mock data with SQLite/PostgreSQL
   - Implement proper persistence

2. **Authentication**
   - Add OAuth for MCP servers
   - Token validation in backend

3. **Monitoring**
   - Add Prometheus metrics
   - Set up error tracking (Sentry)

4. **Deployment**
   - Docker containers for each server
   - Docker Compose for local dev
   - Kubernetes manifests for production

5. **Extended Tools**
   - Email MCP server (Gmail integration)
   - Calendar server (Google Calendar)
   - Note-taking server (Notion)

## Resources

- [MCP Specification](https://modelcontextprotocol.io)
- [Python SDK Docs](https://modelcontextprotocol.github.io/python-sdk/)
- [FastAPI Documentation](https://fastapi.tiangolo.com)
- [Uvicorn Documentation](https://www.uvicorn.org)
