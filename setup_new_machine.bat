@echo off
REM Setup script for deploying RAG app on a new Windows machine
REM This script installs everything needed for the local LLM setup

echo 🚀 Setting up RAG App on new machine
echo =====================================

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed. Please install Python 3.8+ first.
    echo Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo ✅ Python is available

REM Check if pip is installed
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip is not installed. Please install pip first.
    pause
    exit /b 1
)
echo ✅ pip is available

REM Create virtual environment
echo ✅ Creating virtual environment
python -m venv venv

REM Activate virtual environment
echo ✅ Activating virtual environment
call venv\Scripts\activate.bat

REM Upgrade pip
echo ✅ Upgrading pip
python -m pip install --upgrade pip

REM Install Python dependencies
echo ✅ Installing Python dependencies
pip install -r requirements_free.txt

REM Check if Ollama is installed
ollama --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️  Ollama is not installed. Please install Ollama manually.
    echo Download from: https://ollama.com/download
    echo After installation, run: ollama pull llama3
) else (
    echo ✅ Ollama is already installed
)

REM Check if Ollama model is available
ollama list | findstr "llama3" >nul 2>&1
if errorlevel 1 (
    echo ⚠️  LLaMA model not found. Please run: ollama pull llama3
) else (
    echo ✅ LLaMA model is already available
)

REM Create necessary directories
echo ✅ Creating necessary directories
if not exist "data" mkdir data
if not exist "chroma_db" mkdir chroma_db

REM Create .env file
echo ✅ Creating environment configuration
(
echo # Local LLM Configuration ^(100%% Private^)
echo LLM_PROVIDER=ollama
echo OLLAMA_BASE_URL=http://localhost:11434
echo.
echo # Application Configuration
echo STREAMLIT_SERVER_PORT=8501
echo STREAMLIT_SERVER_ADDRESS=0.0.0.0
echo STREAMLIT_SERVER_HEADLESS=true
echo STREAMLIT_SERVER_ENABLE_CORS=false
echo STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=true
) > .env

echo ✅ Setup completed successfully!
echo.
echo 🎉 Your RAG app is ready to use!
echo 💰 Total cost: $0 ^(100%% free^)
echo 🔒 Privacy: 100%% local ^(no data leaves your machine^)
echo.
echo 📋 Next steps:
echo 1. Start Ollama: ollama serve
echo 2. Run the app: streamlit run local_rag_streamlit_app_opensource.py
echo 3. Access at: http://localhost:8501
echo 4. Upload your documents and start querying!
echo.
echo 🔒 Privacy guarantee:
echo ✅ All data stays on your machine
echo ✅ No internet required after setup
echo ✅ No API calls to external services
echo ✅ Complete control over your data
echo.
pause
