# 🚀 Aethera Assist - Quick Setup Guide

## Prerequisites
- ✅ Python 3.13.5 (installed)
- ✅ Node.js v22.16.0 (installed)
- ⚠️ Gemini API Key (required)

## Setup Steps

### Step 1: Get Your Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Click "Create API Key"
3. Copy your API key

### Step 2: Configure Environment

1. Open `.env.example` in the project root
2. Create a new file called `.env` (copy from `.env.example`)
3. Replace `your_api_key_here` with your actual Gemini API key:
   ```
   GEMINI_API_KEY=AIza...your_key_here
   ```

### Step 3: Install Dependencies

Dependencies are already installed! ✅

If you need to reinstall:
```bash
cd backend
pip install -r requirements.txt
```

### Step 4: Start the Application

**Easy Method (Windows):**

1. Double-click `start-server.bat` to start the backend
2. Double-click `start-frontend.bat` to start the frontend
3. Open http://localhost:8080 in your browser

**Manual Method:**

Terminal 1 (Backend):
```bash
cd backend
python main.py
```

Terminal 2 (Frontend):
```bash
cd frontend
python -m http.server 8080
```

Then open http://localhost:8080

## What You'll See

### Backend (Terminal 1)
```
╔═══════════════════════════════════════════╗
║     Aethera Assist - Backend Server      ║
╚═══════════════════════════════════════════╝

🌐 Server: http://0.0.0.0:8000
📚 Docs: http://0.0.0.0:8000/docs
🔧 Debug Mode: True

🚀 Initializing Aethera Assist agents...
✅ All agents initialized successfully!
```

### Frontend (Browser)
- Beautiful dark-themed dashboard
- Task management interface
- Real-time chat with AI agents
- Productivity insights and stats
- Intelligent schedule generation

## Features to Try

1. **Add a Task**
   - Fill in the form with a task title
   - Set a due date and priority
   - Click "Add Task"

2. **Generate Schedule**
   - Add a few tasks first
   - Click "Generate Schedule"
   - See your optimized daily plan

3. **Chat with Agents**
   - Select an agent (Motivation, Planner, or Collector)
   - Ask questions like:
     - "How am I doing?"
     - "What's my workload?"
     - "Show me my priorities"

4. **Track Progress**
   - Complete tasks to see your streak grow
   - Monitor your completion rate
   - Get burnout risk assessments

## Troubleshooting

### Backend won't start
- Check that port 8000 is not in use
- Verify your Gemini API key is set in `.env`
- Make sure dependencies are installed

### Frontend shows "Offline"
- Make sure the backend is running first
- Check that the backend is on http://localhost:8000
- Look for errors in the browser console (F12)

### Tasks not appearing
- Check the browser console for errors
- Verify the backend terminal shows no errors
- Try refreshing the page

## Next Steps

- Add real Gmail/Calendar integration
- Implement Discord bot for task collection
- Add mobile app support
- Deploy to production

## Support

For issues or questions:
1. Check the backend terminal for error messages
2. Open browser DevTools (F12) and check the Console
3. Review the API docs at http://localhost:8000/docs
