@echo off
REM Traffic Violation Prediction System - Startup Script
REM This script starts all project services

echo.
echo ============================================================
echo   Starting Intelligent Urban Traffic Prediction System
echo ============================================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    exit /b 1
)

REM Activate virtual environment
echo [1/3] Activating Python virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    exit /b 1
)

REM Start the API server
echo.
echo [2/3] Starting API Server...
echo   - Port: 8001
echo   - URL: http://localhost:8001
echo   - Documentation: http://localhost:8001/docs
echo.

REM Run in new window or background
python api_server_light.py

echo.
echo [3/3] System startup complete!
echo.
echo Access your system at:
echo   - API: http://localhost:8001
echo   - Health Check: http://localhost:8001/health
echo   - Documentation: http://localhost:8001/docs
echo   - Dashboard: Open dashboard.html in your browser
echo.
echo Press Ctrl+C to stop the server.
echo.
