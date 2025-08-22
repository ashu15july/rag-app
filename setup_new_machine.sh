#!/bin/bash

# Setup script for deploying RAG app on a new machine
# This script installs everything needed for the local LLM setup

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}🚀 Setting up RAG App on new machine${NC}"
echo -e "${BLUE}=====================================${NC}"

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check if Python is installed
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    print_error "Python is not installed. Please install Python 3.8+ first."
    exit 1
fi

print_status "Python is available"

# Check if pip is installed
if ! command -v pip3 &> /dev/null && ! command -v pip &> /dev/null; then
    print_error "pip is not installed. Please install pip first."
    exit 1
fi

print_status "pip is available"

# Create virtual environment
print_status "Creating virtual environment"
python3 -m venv venv 2>/dev/null || python -m venv venv

# Activate virtual environment
print_status "Activating virtual environment"
source venv/bin/activate 2>/dev/null || venv\Scripts\activate

# Upgrade pip
print_status "Upgrading pip"
pip install --upgrade pip

# Install Python dependencies
print_status "Installing Python dependencies"
pip install -r requirements_free.txt

# Check if Ollama is installed
if ! command -v ollama &> /dev/null; then
    print_warning "Ollama is not installed. Installing now..."
    
    # Detect OS and install Ollama
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        # Linux
        curl -fsSL https://ollama.com/install.sh | sh
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        # macOS
        curl -fsSL https://ollama.com/install.sh | sh
    elif [[ "$OSTYPE" == "msys" ]] || [[ "$OSTYPE" == "cygwin" ]]; then
        # Windows
        print_warning "Please download Ollama from https://ollama.com/download for Windows"
        print_warning "After installation, run: ollama pull llama3"
    else
        print_error "Unsupported OS. Please install Ollama manually from https://ollama.com"
    fi
else
    print_status "Ollama is already installed"
fi

# Check if Ollama model is available
if command -v ollama &> /dev/null; then
    print_status "Checking for LLaMA model"
    if ! ollama list | grep -q "llama3"; then
        print_warning "LLaMA model not found. Downloading now..."
        ollama pull llama3
    else
        print_status "LLaMA model is already available"
    fi
fi

# Create necessary directories
print_status "Creating necessary directories"
mkdir -p data chroma_db

# Create .env file
print_status "Creating environment configuration"
cat > .env << EOF
# Local LLM Configuration (100% Private)
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434

# Application Configuration
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0
STREAMLIT_SERVER_HEADLESS=true
STREAMLIT_SERVER_ENABLE_CORS=false
STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=true
EOF

print_status "Setup completed successfully!"

echo -e "${BLUE}🎉 Your RAG app is ready to use!${NC}"
echo -e "${GREEN}💰 Total cost: $0 (100% free)${NC}"
echo -e "${GREEN}🔒 Privacy: 100% local (no data leaves your machine)${NC}"

echo -e "${BLUE}📋 Next steps:${NC}"
echo "1. Start Ollama: ollama serve"
echo "2. Run the app: streamlit run local_rag_streamlit_app_opensource.py"
echo "3. Access at: http://localhost:8501"
echo "4. Upload your documents and start querying!"

echo -e "${BLUE}🔒 Privacy guarantee:${NC}"
echo "✅ All data stays on your machine"
echo "✅ No internet required after setup"
echo "✅ No API calls to external services"
echo "✅ Complete control over your data"
