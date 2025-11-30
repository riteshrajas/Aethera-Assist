# Aethera Assist: AI Student Workflow & Stress Manager

A personalized academic agent built with ADK and Gemini to manage tasks, reduce stress, and organize a student's entire workflow.

## Architecture

### Backend (Python + ADK)
- **Framework**: FastAPI server with ADK agents
- **Agents**: 
  - Collector Agent: Gathers tasks from multiple sources
  - Planner Agent: Prioritizes and schedules tasks
  - Motivation Agent: Tracks habits and provides encouragement
  - Summarizer Agent: Compresses session history
- **Communication**: Agent-to-Agent (A2A) protocol
- **Memory**: InMemorySessionService + MemoryBank

### Frontend (Web)
- **Tech Stack**: HTML, CSS, JavaScript
- **Features**: 
  - Real-time task dashboard
  - Interactive schedule view
  - Agent chat interface
  - Progress tracking

## Project Structure

```
aethera-assist/
├── backend/
│   ├── agents/
│   │   ├── collector_agent.py
│   │   ├── planner_agent.py
│   │   ├── motivation_agent.py
│   │   └── summarizer_agent.py
│   ├── services/
│   │   ├── memory_service.py
│   │   └── prioritization.py
│   ├── api/
│   │   └── routes.py
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── styles/
│   │   └── main.css
│   ├── scripts/
│   │   └── app.js
│   └── assets/
└── README.md
```

## Quick Start

### 1. Configure API Key

1. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```

2. Edit `.env` and add your Gemini API key:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

### 2. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 3. Start the Application

**Option A: Using Batch Scripts (Windows)**

1. Open **Terminal 1** and run:
   ```bash
   start-server.bat
   ```

2. Open **Terminal 2** and run:
   ```bash
   start-frontend.bat
   ```

3. Open your browser to: `http://localhost:8080`

**Option B: Manual Start**

1. **Terminal 1** - Start backend:
   ```bash
   cd backend
   python main.py
   ```

2. **Terminal 2** - Start frontend:
   ```bash
   cd frontend
   python -m http.server 8080
   ```

3. Open your browser to: `http://localhost:8080`

### 4. Using the Application

1. **Add Tasks**: Fill out the form to add tasks with titles, descriptions, due dates, and priorities
2. **View Tasks**: See all your tasks with intelligent priority scores
3. **Generate Schedule**: Click "Generate Schedule" to create an optimized daily plan
4. **Chat with Agents**: 
   - **Motivation Agent**: Get encouragement and habit insights
   - **Planner Agent**: Ask about your schedule and workload
   - **Collector Agent**: Learn about task sources
5. **Track Progress**: Monitor your completion rate, streak, and productivity insights

## API Endpoints

- `POST /api/tasks/add` - Add a new task
- `GET /api/tasks` - Get all tasks
- `GET /api/schedule` - Get prioritized schedule
- `POST /api/chat` - Chat with agents
- `GET /api/insights` - Get productivity insights

## Features

- ✅ Intelligent task aggregation
- ✅ Smart prioritization engine
- ✅ Dynamic schedule generation
- ✅ Proactive habit tracking
- ✅ Adaptive memory system
