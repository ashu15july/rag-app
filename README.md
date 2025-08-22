# Local RAG Streamlit App

## 🆓 **100% FREE - Open Source RAG Application**

This is a local Retrieval-Augmented Generation (RAG) application built using Streamlit, LangChain, Chroma, and **completely free LLM providers**. It allows you to ingest documents into a vector database and query them via free LLMs. **Optimized for salary extraction from offer letters and employment documents.**

## 🎯 **Why Choose This App?**

- **💰 100% FREE**: No paid APIs, no subscription fees, no hidden costs
- **🔒 Privacy-First**: Your data stays on your machine (with Ollama)
- **🚀 Production Ready**: Same functionality as paid versions
- **🌍 Open Source**: Transparent, community-driven development
- **⚡ No Limits**: No API rate limits or usage restrictions

## Features
- 📄 **Multi-format Support**: Ingest PDFs, DOCX, Excel, CSV and TXT files
- 🗄️ **Local Vector Storage**: Store embeddings in a local ChromaDB
- 🔍 **Natural Language Queries**: Query documents in natural language
- 🤖 **Free LLM Providers**: Ollama, HuggingFace Free, OpenAI Free Tier, Local Models
- 🔒 **Privacy-First**: All processing happens locally on your machine
- 📊 **Source Attribution**: View source documents for each answer
- 💰 **Salary Extraction**: Optimized for extracting salary information from offer letters
- 📁 **Folder Management**: Organize documents in collections/folders
- 🚀 **Production Ready**: Docker support and cloud deployment options

## 🚀 **Quick Start - Choose Your Free Option**

### Option 1: Ollama (Recommended - Local & Free)
```bash
# Deploy with Ollama (runs locally on your machine)
./deploy_free.sh ollama

# Access at http://localhost:8501
```

### Option 2: HuggingFace Free Tier
```bash
# Deploy with HuggingFace free models
./deploy_free.sh huggingface_free

# Get free API key at huggingface.co (optional)
# Access at http://localhost:8501
```

### Option 3: OpenAI Free Tier
```bash
# Deploy with OpenAI free $5 credit
./deploy_free.sh openai_free

# Get free $5 credit at openai.com
# Access at http://localhost:8501
```

### Option 4: Completely Offline
```bash
# Deploy with local models (no internet needed)
./deploy_free.sh local_llm

# Runs entirely on your machine
# Access at http://localhost:8501
```

## 📊 **Free Provider Comparison**

| Provider | Cost | Privacy | Setup | Performance | Internet Required |
|----------|------|---------|-------|-------------|-------------------|
| **Ollama** | Free | Complete | Easy | High | No (after download) |
| **HuggingFace Free** | Free | Cloud | Easy | Medium | Yes |
| **OpenAI Free** | Free ($5 credit) | Cloud | Easy | High | Yes |
| **Local LLM** | Free | Complete | Medium | Medium | No |

## Setup Instructions

### 1. Install Python Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Upgrade pip
pip install -U pip

# Install dependencies
pip install -r requirements_free.txt
```

### 2. Choose Your Free LLM Provider

#### A. Ollama (Privacy-First & Free)
```bash
# Install ollama (see https://ollama.com for latest)
# On Windows: Download from https://ollama.com/download
# On Linux/macOS:
curl -fsSL https://ollama.com/install.sh | sh

# Download the model
ollama pull llama3

# Start ollama
ollama serve
```

#### B. HuggingFace Free Tier
```bash
# Get free API key (optional) at https://huggingface.co/settings/tokens
# Set environment variable:
export HUGGINGFACE_API_KEY="your_free_api_key"
```

#### C. OpenAI Free Tier
```bash
# Get free $5 credit at https://platform.openai.com/
# Set environment variable:
export OPENAI_API_KEY="your_free_api_key"
```

#### D. Local Models (Completely Offline)
```bash
# No setup required - runs entirely on your machine
# Uses small local models for complete privacy
```

### 3. Run the Application
```bash
# Run the open source version
streamlit run local_rag_streamlit_app_opensource.py

# Access at http://localhost:8501
```

## 🆕 **New Machine Setup**

For setting up on a new machine, use the automated setup scripts:

**Linux/macOS:**
```bash
chmod +x setup_new_machine.sh
./setup_new_machine.sh
```

**Windows:**
```cmd
setup_new_machine.bat
```

See [NEW_MACHINE_SETUP.md](NEW_MACHINE_SETUP.md) for detailed instructions.

## File Structure
```
RAG App/
├── local_rag_streamlit_app_opensource.py  # Main application (free version)
├── requirements_free.txt                   # Free dependencies
├── deploy_free.sh                         # Free deployment script
├── setup_new_machine.sh                   # Linux/macOS setup
├── setup_new_machine.bat                  # Windows setup
├── Dockerfile                             # Docker configuration
├── docker-compose.yml                     # Docker Compose setup
├── NEW_MACHINE_SETUP.md                   # New machine setup guide
├── OPENSOURCE_GUIDE.md                    # Open source deployment guide
├── README.md                              # This file
├── CLEANUP_SUMMARY.md                     # Cleanup documentation
├── .gitignore                             # Git ignore rules
├── data/                                  # Your documents
├── chroma_db/                             # Vector database
└── venv/                                  # Python virtual environment
```

## LLM Providers

| Provider | Model | Cost | Privacy | Setup |
|----------|-------|------|---------|-------|
| **Ollama** | LLaMA 3 | Free | Complete | Easy |
| **HuggingFace Free** | DialoGPT | Free | Cloud | Easy |
| **OpenAI Free** | GPT-3.5 | Free ($5) | Cloud | Easy |
| **Local LLM** | DialoGPT Small | Free | Complete | Medium |

## Usage

1. **Upload Documents**: Drag and drop PDFs, DOCX, Excel, CSV, or TXT files
2. **Organize**: Create folders to organize your documents
3. **Query**: Ask questions in natural language
4. **Get Answers**: Receive answers with source document references
5. **Extract Information**: Optimized for salary and employment details

## Common Issues

1. **Ollama Connection Error**
   - Make sure Ollama is running: `ollama serve`
   - Verify the model is pulled: `ollama list`
   - Check if the model name matches: `llama3`

2. **Missing Dependencies**
   - Reinstall requirements: `pip install -r requirements_free.txt`

3. **Memory Issues**
   - Reduce chunk size in the code (CHUNK_SIZE variable)
   - Process fewer documents at once
   - Close other applications to free up RAM

4. **File Loading Errors**
   - Ensure files are not corrupted
   - Check file permissions
   - Verify file format is supported

5. **Vector Store Issues**
   - If you encounter embedding dimension errors, the app will automatically recreate the vector store
   - The app includes fallback mechanisms for compatibility

## Performance Tips
- Use SSD storage for better vector database performance
- Ensure sufficient RAM (8GB+ recommended)
- Close unnecessary applications while processing large documents
- Consider using smaller models for faster inference
- Use local models for development

## Extensions & Customization

### Alternative Models
You can easily switch to other LLM models:
```python
# In the get_llm_model function, change:
model="llama3"  # or "mistral", "gpt-4", "claude-3", etc.
```

### Vector Store Options
For larger datasets, consider:
- **FAISS**: Better for large-scale similarity search
- **Milvus**: Production-ready vector database
- **Pinecone**: Cloud-based vector database

### Embedding Models
You can change the embedding model by modifying the embeddings configuration:
```python
# In the get_embeddings_model function:
model_name="all-mpnet-base-v2"  # Alternative model
```

## Privacy & Security
- All data processing happens locally on your machine (with Ollama)
- No data is sent to external services (with local setup)
- Vector database is stored locally in the `chroma_db/` folder
- Documents remain in your `data/` folder structure
- API keys are stored securely in environment variables

## Cost Optimization

### Local Deployment (Ollama)
- **Cost**: Free
- **Privacy**: Complete (no data leaves your machine)
- **Performance**: Depends on your hardware

### Free Cloud LLM Providers
- **HuggingFace Free**: Completely free
- **OpenAI Free**: $5 free credit
- **Local Models**: Completely free

### Cost Management Tips
- Use local models for development
- Implement response caching
- Monitor API usage
- Use free tiers for production

## License
This project is open source and available under the MIT License.

## Contributing
Feel free to submit issues, feature requests, or pull requests to improve this application.

## Support
For open source setup and deployment, see [OPENSOURCE_GUIDE.md](OPENSOURCE_GUIDE.md) for detailed instructions.
For new machine setup, see [NEW_MACHINE_SETUP.md](NEW_MACHINE_SETUP.md).

## 🎉 **Start Using Your Free RAG App Today!**

**Total cost: $0** | **Setup time: 10 minutes** | **Features: All the same as paid versions**
