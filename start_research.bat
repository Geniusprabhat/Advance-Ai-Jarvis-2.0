@echo off
echo ========================================
echo   Jarvis 2.0 Research Mode - NO RESTRICTIONS
echo ========================================
echo.
echo Starting Jarvis in RESEARCH MODE...
echo NO FILTERS - NO RESTRICTIONS - RESEARCH ONLY
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Set research environment variables
set RESEARCH_MODE=true
set NO_FILTERS=true
set ALLOW_ALL_COMMANDS=true
set ALLOW_ALL_NETWORKS=true
set ALLOW_ALL_FILES=true
set DETAILED_LOGGING=true

echo [INFO] Research mode activated
echo [INFO] All restrictions disabled
echo [INFO] Detailed logging enabled
echo.

REM Start LLM Server (Research Mode)
echo Starting LLM Server (Research Mode)...
start "Jarvis LLM Research Server" cmd /k "python backend\llm_server.py"

REM Start SD Server
echo Starting Stable Diffusion Server...
start "Jarvis SD Server" cmd /k "python backend\sd_server.py"

REM Start Voice Server (Research Mode)
echo Starting Voice Server (Research Mode)...
start "Jarvis Voice Research Server" cmd /k "python backend\voice_server.py"

REM Start File Manager (No Restrictions)
echo Starting File Manager (No Restrictions)...
start "Jarvis File Manager" cmd /k "python backend\file_manager.py"

REM Start Research Engine
echo Starting Research Engine...
start "Jarvis Research Engine" cmd /k "python backend\research_engine.py"

REM Start Security Lab (Research Mode - No Restrictions)
echo Starting Security Lab (Research Mode - No Restrictions)...
start "Jarvis Security Research Lab" cmd /k "python backend\security_lab.py"

echo.
echo ========================================
echo   RESEARCH MODE ACTIVATED
echo ========================================
echo.
echo All services are starting in RESEARCH MODE:
echo - NO content filters
echo - NO safety restrictions
echo - NO command limitations
echo - NO network restrictions
echo - NO file restrictions
echo - Detailed logging enabled
echo.
echo Frontend will be available at: http://localhost:3000
echo.
echo IMPORTANT: This is for RESEARCH PURPOSES ONLY
echo Use responsibly and ethically!
echo.
pause
