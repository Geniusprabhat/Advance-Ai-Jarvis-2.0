@echo off
echo Starting Jarvis 2.0 Backend Services...
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Start LLM Server
echo Starting LLM Server...
start "Jarvis LLM Server" cmd /k "python backend\llm_server.py"

REM Start SD Server
echo Starting Stable Diffusion Server...
start "Jarvis SD Server" cmd /k "python backend\sd_server.py"

REM Start Voice Server
echo Starting Voice Server...
start "Jarvis Voice Server" cmd /k "python backend\voice_server.py"

REM Start File Manager
echo Starting File Manager...
start "Jarvis File Manager" cmd /k "python backend\file_manager.py"

REM Start Research Engine
echo Starting Research Engine...
start "Jarvis Research Engine" cmd /k "python backend\research_engine.py"

REM Start Security Lab
echo Starting Security Lab...
start "Jarvis Security Lab" cmd /k "python backend\security_lab.py"

echo.
echo All backend services are starting...
echo Check the individual command windows for status.
echo.
echo Frontend will be available at: http://localhost:3000
echo.
pause
