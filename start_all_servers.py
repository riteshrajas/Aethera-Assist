#!/usr/bin/env python
"""
Start all MCP servers and the backend in parallel

Run: python start_all_servers.py
Or: python -m concurrent.futures start_all_servers.py
"""

import subprocess
import sys
import os
import time
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))


def start_server(name: str, command: list, port: int):
    """Start a server process"""
    print(f"\n📦 Starting {name}...")
    print(f"   Command: {' '.join(command)}")
    print(f"   Port: {port}")
    
    try:
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        return process
    except Exception as e:
        print(f"❌ Failed to start {name}: {e}")
        return None


def main():
    """Start all servers"""
    print("""
    ╔════════════════════════════════════════════════╗
    ║  Aethera Assist - Multi-Server Startup Script ║
    ╚════════════════════════════════════════════════╝
    """)
    
    # Get Python executable
    python = sys.executable
    backend_dir = Path(__file__).parent / "backend"
    
    processes = []
    
    # Start MCP Task Server (port 8001)
    task_server = start_server(
        "MCP Task Server",
        [python, "-m", "uvicorn", "mcp_servers.task_server:mcp", 
         "--host", "127.0.0.1", "--port", "8001"],
        8001,
    )
    if task_server:
        processes.append(("Task Server", task_server))
    
    time.sleep(2)  # Stagger starts
    
    # Start MCP Schedule Server (port 8002)
    schedule_server = start_server(
        "MCP Schedule Server",
        [python, "-m", "uvicorn", "mcp_servers.schedule_server:mcp", 
         "--host", "127.0.0.1", "--port", "8002"],
        8002,
    )
    if schedule_server:
        processes.append(("Schedule Server", schedule_server))
    
    time.sleep(2)  # Stagger starts
    
    # Start Backend (port 8000)
    backend_process = start_server(
        "Aethera Backend",
        [python, "main.py"],
        8000,
    )
    if backend_process:
        processes.append(("Backend", backend_process))
    
    print("""
    ✅ All servers starting...
    
    🚀 Available endpoints:
       • MCP Task Server:     http://127.0.0.1:8001/mcp
       • MCP Schedule Server: http://127.0.0.1:8002/mcp
       • Backend API:         http://127.0.0.1:8000
       • API Docs:            http://127.0.0.1:8000/docs
    
    Press Ctrl+C to stop all servers
    """)
    
    try:
        # Monitor processes
        while True:
            time.sleep(1)
            for name, process in processes:
                if process.poll() is not None:
                    print(f"⚠️ {name} process ended (exit code: {process.returncode})")
    except KeyboardInterrupt:
        print("\n\n🛑 Shutting down all servers...")
        for name, process in processes:
            try:
                process.terminate()
                print(f"   Stopped: {name}")
            except Exception as e:
                print(f"   Error stopping {name}: {e}")
        
        # Give processes time to shut down
        time.sleep(2)
        
        # Force kill any remaining processes
        for name, process in processes:
            if process.poll() is None:
                process.kill()
        
        print("✅ All servers stopped")
        sys.exit(0)


if __name__ == "__main__":
    os.chdir(Path(__file__).parent / "backend")
    main()
