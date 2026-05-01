@echo off
REM ============================================================
REM JARVIS Setup Script for Windows
REM Adapted from macOS setup.sh
REM ============================================================

echo.
echo   =====================================
echo   J.A.R.V.I.S. Setup Script
echo   Windows Edition
echo   =====================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.11+ from https://www.python.org/
    exit /b 1
)
echo [OK] Python installed

REM Check Node.js
node --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Node.js is not installed or not in PATH
    echo Please install Node.js 18+ from https://nodejs.org/
    exit /b 1
)
echo [OK] Node.js installed

REM Step 1: Create Python virtual environment
echo.
echo [1/5] Creating Python virtual environment...
if not exist .venv (
    python -m venv .venv
    echo [OK] Virtual environment created
) else (
    echo [OK] Virtual environment already exists
)

REM Activate virtual environment
call .venv\Scripts\activate.bat
echo [OK] Virtual environment activated

REM Upgrade pip
echo.
echo [2/5] Upgrading pip...
python -m pip install --upgrade pip --quiet
echo [OK] pip upgraded

REM Step 2: Install Python dependencies
echo.
echo [3/5] Installing Python dependencies...
echo This may take 2-5 minutes on first run.
echo.

REM Install core packages
echo   [1/6] Installing API server packages...
pip install "fastapi>=0.115.0" "uvicorn[standard]>=0.34.0" "httpx>=0.28.0" "pydantic>=2.10.0" "websockets>=14.0" --quiet
echo [OK] API server packages

echo   [2/6] Installing speech-to-text...
pip install "faster-whisper>=1.1.0" --quiet
echo [OK] faster-whisper

echo   [3/6] Installing text-to-speech...
pip install "edge-tts>=6.1.0" "soundfile>=0.13.0" --quiet
echo [OK] Edge TTS

echo   [4/6] Installing audio packages...
pip install "pyaudio>=0.2.14" "numpy>=2.0.0" --quiet
if %errorlevel% neq 0 (
    echo [WARN] PyAudio failed to install (common on Windows)
    echo You may need to install PortAudio first or use alternative audio input
)
echo [OK] Audio packages (with warnings)

echo   [5/6] Installing memory and utilities...
pip install "chromadb>=0.6.0" "python-dotenv>=1.0.0" --quiet
echo [OK] Memory and utilities

echo   [6/6] Installing web tools...
pip install "ddgs>=7.0.0" "beautifulsoup4>=4.12.0" "playwright>=1.49.0" --quiet
echo [OK] Web tools

REM Step 3: Install Anthropic SDK
echo.
echo [4/5] Installing Anthropic SDK...
pip install "anthropic>=0.52.0" --quiet
echo [OK] Anthropic SDK

REM Step 4: Create data directories
echo.
echo [5/5] Creating data directories...
if not exist data\memory\chroma mkdir data\memory\chroma
if not exist data\logs mkdir data\logs
if not exist data\models mkdir data\models
if not exist data\profile mkdir data\profile
echo [OK] Data directories created

REM Done
echo.
echo   =====================================
echo   JARVIS setup complete!
echo   =====================================
echo.
echo   Next steps:
echo.
echo   1. Copy .env.example to .env and add your API keys:
echo      copy .env.example .env
echo      (Edit .env and add your ANTHROPIC_API_KEY)
echo.
echo   2. Install Ollama for local models (optional but recommended):
echo      Download from https://ollama.com/download
echo      After installation, run: ollama pull llama3.1:8b
echo.
echo   3. Start JARVIS:
echo      .venv\Scripts\activate
echo      python -m jarvis.main text     (Text mode)
echo      python -m jarvis.main server  (Server mode for web UI)
echo      python -m jarvis.main voice    (Voice mode)
echo      python -m jarvis.main full     (Full mode with web UI)
echo.
pause
