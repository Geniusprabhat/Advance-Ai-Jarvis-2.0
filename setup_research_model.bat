@echo off
echo ========================================
echo   Setting up Jarvis Research Model
echo   NO RESTRICTIONS - RESEARCH ONLY
echo ========================================
echo.

REM Check if Ollama is installed
ollama --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Ollama is not installed or not in PATH
    echo Please install Ollama from: https://ollama.ai/download
    pause
    exit /b 1
)

echo [INFO] Ollama found, proceeding with setup...
echo.

REM Download base model if not exists
echo [INFO] Downloading Llama 3 8B base model...
ollama pull llama3:8b

REM Create custom research model
echo [INFO] Creating custom research model (no restrictions)...
ollama create jarvis-research -f Modelfile

echo.
echo ========================================
echo   RESEARCH MODEL SETUP COMPLETE
echo ========================================
echo.
echo Model: jarvis-research
echo Status: NO RESTRICTIONS
echo Purpose: RESEARCH ONLY
echo.
echo To test the model:
echo ollama run jarvis-research
echo.
echo To start Jarvis with research model:
echo .\start_research.bat
echo.
pause
