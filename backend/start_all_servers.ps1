# Aethera Assist - Start All Servers
# This script starts all MCP servers and the main backend

Write-Host ""
Write-Host "╔════════════════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║         Aethera Assist - Server Startup               ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════════════════╝" -ForegroundColor Cyan
Write-Host ""

$backendPath = $PSScriptRoot

# Check if Python is available
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✅ Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "❌ Python not found. Please install Python first." -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "Starting MCP Servers..." -ForegroundColor Yellow
Write-Host ""

# Start Task Server (Port 8001)
Write-Host "🚀 Starting Task Server on port 8001..." -ForegroundColor Cyan
$taskServer = Start-Process python -ArgumentList "mcp_servers\task_server.py" -WorkingDirectory $backendPath -PassThru -WindowStyle Normal
Start-Sleep -Seconds 2

# Start Schedule Server (Port 8002)
Write-Host "🚀 Starting Schedule Server on port 8002..." -ForegroundColor Cyan
$scheduleServer = Start-Process python -ArgumentList "mcp_servers\schedule_server.py" -WorkingDirectory $backendPath -PassThru -WindowStyle Normal
Start-Sleep -Seconds 2

# Wait for servers to initialize
Write-Host ""
Write-Host "⏳ Waiting for MCP servers to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Check if servers are running
Write-Host ""
Write-Host "Checking server status..." -ForegroundColor Yellow

$port8001 = Get-NetTCPConnection -LocalPort 8001 -ErrorAction SilentlyContinue
$port8002 = Get-NetTCPConnection -LocalPort 8002 -ErrorAction SilentlyContinue

if ($port8001) {
    Write-Host "✅ Task Server (8001) is running" -ForegroundColor Green
} else {
    Write-Host "⚠️  Task Server (8001) may not be running" -ForegroundColor Yellow
}

if ($port8002) {
    Write-Host "✅ Schedule Server (8002) is running" -ForegroundColor Green
} else {
    Write-Host "⚠️  Schedule Server (8002) may not be running" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "🚀 Starting Main Backend on port 8000..." -ForegroundColor Cyan
Write-Host ""

# Start Main Backend (Port 8000)
python main.py

# Cleanup on exit
Write-Host ""
Write-Host "Shutting down servers..." -ForegroundColor Yellow

if ($taskServer -and !$taskServer.HasExited) {
    Stop-Process -Id $taskServer.Id -Force
    Write-Host "✅ Task Server stopped" -ForegroundColor Green
}

if ($scheduleServer -and !$scheduleServer.HasExited) {
    Stop-Process -Id $scheduleServer.Id -Force
    Write-Host "✅ Schedule Server stopped" -ForegroundColor Green
}

Write-Host ""
Write-Host "All servers stopped." -ForegroundColor Cyan
