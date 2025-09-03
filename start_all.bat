@echo off
echo ========================================
echo    JARVIS 2.0 - AI ASSISTANT STARTUP
echo ========================================
echo.

:: Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.10+ and try again
    pause
    exit /b 1
)

:: Check if Node.js is installed
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    echo Please install Node.js 18+ and try again
    pause
    exit /b 1
)

:: Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

:: Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

:: Install Python dependencies if requirements.txt exists
if exist "requirements.txt" (
    echo Installing Python dependencies...
    pip install -r requirements.txt
)

:: Check if Ollama is running
echo Checking Ollama service...
curl -s http://localhost:11434/api/tags >nul 2>&1
if errorlevel 1 (
    echo WARNING: Ollama is not running
    echo Please start Ollama with: ollama serve
    echo.
)

:: Check if AUTOMATIC1111 is running
echo Checking Stable Diffusion service...
curl -s http://localhost:7860/sdapi/v1/sd-models >nul 2>&1
if errorlevel 1 (
    echo WARNING: AUTOMATIC1111 is not running
    echo Please start AUTOMATIC1111 with: python launch.py --api --listen --port 7860
    echo.
)

:: Create necessary directories
if not exist "data" mkdir data
if not exist "data\documents" mkdir data\documents
if not exist "data\generated_files" mkdir data\generated_files
if not exist "data\conversations" mkdir data\conversations
if not exist "logs" mkdir logs

:: Start backend services
echo Starting Jarvis backend services...
start "Jarvis LLM Server" cmd /k "venv\Scripts\activate.bat && python backend\llm_server.py"
timeout /t 3 /nobreak >nul

start "Jarvis SD Server" cmd /k "venv\Scripts\activate.bat && python backend\sd_server.py"
timeout /t 3 /nobreak >nul

start "Jarvis Voice Server" cmd /k "venv\Scripts\activate.bat && python backend\voice_server.py"
timeout /t 3 /nobreak >nul

:: Start frontend
echo Starting Jarvis UI...
cd frontend
if not exist "node_modules" (
    echo Installing Node.js dependencies...
    npm install
)
start "Jarvis UI" cmd /k "npm start"
cd ..

echo.
echo ========================================
echo    JARVIS 2.0 IS STARTING UP...
echo ========================================
echo.
echo Services starting:
echo - LLM Server (Ollama integration)
echo - Stable Diffusion Server
echo - Voice Server (STT/TTS)
echo - Electron UI
echo.
echo Please wait for all services to initialize...
echo.
echo Press any key to open the main UI...
pause >nul

:: Open the UI in default browser
start http://localhost:3000

echo.
echo Jarvis 2.0 is ready! 
echo Access the UI at: http://localhost:3000
echo.
echo Press Ctrl+C in any service window to stop that service
echo.
pause
