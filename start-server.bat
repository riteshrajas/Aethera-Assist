@echo off
echo.
echo ╔═══════════════════════════════════════════╗
echo ║     Aethera Assist - Starting Servers    ║
echo ╚═══════════════════════════════════════════╝
echo.

REM Check if .env exists
if not exist ".env" (
    echo ⚠️  Warning: .env file not found!
    echo Creating .env from .env.example...
    copy .env.example .env
    echo.
    echo ⚠️  IMPORTANT: Please edit .env and add your GEMINI_API_KEY
    echo Press any key to continue anyway...
    pause >nul
)

echo 🚀 Starting backend server...
echo.
cd backend
start cmd /k "python main.py"
cd ..

echo 🚀 Starting frontend server...
echo.
cd frontend
if not exist "node_modules" (
    echo Installing frontend dependencies...
    npm install
)
start cmd /k "npm run dev"
cd ..
