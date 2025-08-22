#!/bin/bash

# Open Source RAG App Deployment Script
# Usage: ./deploy_free.sh [provider]
# All providers are completely FREE!

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
PROVIDER=${1:-ollama}

echo -e "${BLUE}🆓 Open Source RAG App Deployment${NC}"
echo -e "${BLUE}================================${NC}"
echo -e "${GREEN}💡 All options are completely FREE!${NC}"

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

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    print_error "Docker is not installed. Please install Docker first."
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    print_error "Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

print_status "Docker and Docker Compose are available"

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    print_status "Creating .env file"
    cat > .env << EOF
# Free LLM Provider Configuration
LLM_PROVIDER=$PROVIDER
OPENAI_API_KEY=
HUGGINGFACE_API_KEY=
OLLAMA_BASE_URL=http://ollama:11434

# Application Configuration
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0
STREAMLIT_SERVER_HEADLESS=true
STREAMLIT_SERVER_ENABLE_CORS=false
STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=true
EOF
fi

# Update .env file based on provider
update_env() {
    local provider=$1
    
    case $provider in
        "ollama")
            sed -i "s/LLM_PROVIDER=.*/LLM_PROVIDER=ollama/" .env
            print_status "Configured for Ollama (Free local LLM)"
            print_warning "You'll need to install Ollama locally or use the Docker version"
            ;;
        "huggingface_free")
            sed -i "s/LLM_PROVIDER=.*/LLM_PROVIDER=huggingface_free/" .env
            print_status "Configured for HuggingFace Free Tier"
            print_warning "Optional: Get free API key at huggingface.co"
            ;;
        "openai_free")
            sed -i "s/LLM_PROVIDER=.*/LLM_PROVIDER=openai_free/" .env
            print_status "Configured for OpenAI Free Tier"
            print_warning "Get free $5 credit at openai.com"
            ;;
        "local_llm")
            sed -i "s/LLM_PROVIDER=.*/LLM_PROVIDER=local_llm/" .env
            print_status "Configured for Local LLM (Completely offline)"
            print_warning "No API key needed - runs entirely on your machine"
            ;;
        *)
            print_error "Unsupported provider: $provider"
            print_warning "Supported free providers: ollama, huggingface_free, openai_free, local_llm"
            exit 1
            ;;
    esac
}

# Update environment configuration
update_env $PROVIDER

# Create necessary directories
print_status "Creating necessary directories"
mkdir -p data chroma_db

# Build and start services
print_status "Building and starting services"
docker-compose up -d --build

# Wait for services to be ready
print_status "Waiting for services to be ready..."
sleep 30

# Check if services are running
if docker-compose ps | grep -q "Up"; then
    print_status "Services are running successfully!"
    
    # Get the URL
    echo -e "${BLUE}🌐 Application URL: http://localhost:8501${NC}"
    echo -e "${BLUE}🔧 Ollama URL: http://localhost:11434${NC}"
    
    # Show logs
    echo -e "${BLUE}📋 Recent logs:${NC}"
    docker-compose logs --tail=10
    
    print_status "Deployment completed successfully!"
    
    # Provider-specific instructions
    case $PROVIDER in
        "ollama")
            print_warning "For Ollama, you may need to pull a model:"
            echo "  docker-compose exec ollama ollama pull llama3"
            ;;
        "huggingface_free")
            print_warning "For HuggingFace Free Tier:"
            echo "  - Get free API key at huggingface.co"
            echo "  - Add HUGGINGFACE_API_KEY to .env file"
            ;;
        "openai_free")
            print_warning "For OpenAI Free Tier:"
            echo "  - Get free $5 credit at openai.com"
            echo "  - Add OPENAI_API_KEY to .env file"
            ;;
        "local_llm")
            print_warning "Local LLM is completely offline:"
            echo "  - No API key needed"
            echo "  - Models will be downloaded automatically"
            ;;
    esac
    
else
    print_error "Services failed to start. Check logs:"
    docker-compose logs
    exit 1
fi

echo -e "${BLUE}🎉 Free deployment complete!${NC}"
echo -e "${GREEN}💰 Total cost: $0${NC}"
