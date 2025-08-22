# Setting Up RAG App on a New Machine

## 🏠 **Complete Local Setup - 100% Privacy Guaranteed**

This guide shows you how to set up your RAG application on a new machine while keeping all your data completely private and local.

## 🎯 **What You Need to Install on the New Machine**

### Required Components:
1. **Python 3.8+** - For running the application
2. **Ollama** - For local LLM processing
3. **Your RAG App Files** - The application code
4. **LLaMA Model** - The AI model (downloaded automatically)

### What Stays Private:
- ✅ **All your documents** - Processed locally
- ✅ **Vector database** - Stored locally
- ✅ **LLM responses** - Generated locally
- ✅ **No data leaves your machine**

## 🚀 **Quick Setup Options**

### Option 1: Automated Setup (Recommended)

**For Linux/macOS:**
```bash
# Copy your app to the new machine, then run:
chmod +x setup_new_machine.sh
./setup_new_machine.sh
```

**For Windows:**
```cmd
# Copy your app to the new machine, then run:
setup_new_machine.bat
```

### Option 2: Manual Setup

Follow the step-by-step instructions below.

## 📋 **Step-by-Step Manual Setup**

### Step 1: Install Python

**Windows:**
1. Download from [python.org](https://www.python.org/downloads/)
2. Install with "Add to PATH" checked

**Linux:**
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

**macOS:**
```bash
# Using Homebrew
brew install python3

# Or download from python.org
```

### Step 2: Install Ollama

**Windows:**
1. Download from [ollama.com/download](https://ollama.com/download)
2. Run the installer
3. Open PowerShell and run: `ollama pull llama3`

**Linux/macOS:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3
```

### Step 3: Copy Your RAG App

**Option A: Git Clone (if you have a repository)**
```bash
git clone <your-repo-url>
cd rag-app
```

**Option B: Copy Files Manually**
```bash
# Copy these essential files:
# - local_rag_streamlit_app_opensource.py
# - requirements_free.txt
# - setup_new_machine.sh (or .bat for Windows)
# - data/ (your documents)
# - chroma_db/ (your vector database)
```

### Step 4: Set Up Python Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements_free.txt
```

### Step 5: Download the LLM Model

```bash
# Download LLaMA 3 (4.7 GB)
ollama pull llama3

# Or for a smaller, faster model:
ollama pull llama3:3b
```

### Step 6: Create Configuration

Create a `.env` file:
```env
# Local LLM Configuration (100% Private)
LLM_PROVIDER=ollama
OLLAMA_BASE_URL=http://localhost:11434

# Application Configuration
STREAMLIT_SERVER_PORT=8501
STREAMLIT_SERVER_ADDRESS=0.0.0.0
STREAMLIT_SERVER_HEADLESS=true
STREAMLIT_SERVER_ENABLE_CORS=false
STREAMLIT_SERVER_ENABLE_XSRF_PROTECTION=true
```

### Step 7: Run the Application

```bash
# Start Ollama (in a separate terminal)
ollama serve

# Run the RAG app
streamlit run local_rag_streamlit_app_opensource.py
```

## 🔍 **Verifying Your Setup**

### Check Ollama Installation
```bash
ollama --version
ollama list
```

### Check Python Environment
```bash
python --version
pip list | grep streamlit
```

### Test the Application
1. Open browser to `http://localhost:8501`
2. Check that "Ollama" is selected as LLM provider
3. Upload a test document
4. Ask a question to verify it works

## 📁 **What to Copy Between Machines**

### Essential Files:
```
RAG App/
├── local_rag_streamlit_app_opensource.py  # Main application
├── requirements_free.txt                   # Dependencies
├── setup_new_machine.sh                   # Linux/macOS setup
├── setup_new_machine.bat                  # Windows setup
├── data/                                  # Your documents
└── chroma_db/                             # Vector database
```

### Optional Files:
```
RAG App/
├── README.md                              # Documentation
├── OPENSOURCE_GUIDE.md                    # Detailed guide
├── OPENSOURCE_GUIDE.md                    # Open source deployment guide
└── .env                                   # Configuration (auto-created)
```

## 🔒 **Privacy Verification**

### Network Monitoring
```bash
# Check that no external connections are made
# Use your firewall or network monitoring tools
```

### Disconnect Internet Test
1. Disconnect from the internet
2. Run the application
3. Verify it still works
4. All processing should happen locally

### Ollama Logs
```bash
# Check Ollama is running locally
curl http://localhost:11434/api/tags
```

## 🚀 **Deployment Options**

### Option 1: Single Machine
```bash
# Everything runs on one machine
ollama serve
streamlit run local_rag_streamlit_app_opensource.py
```

### Option 2: Ollama on Separate Machine
```bash
# Run Ollama on a powerful machine
# Connect your app to it
export OLLAMA_BASE_URL=http://powerful-machine:11434
```

### Option 3: Docker Deployment
```bash
# Use the provided Docker setup
./deploy_free.sh ollama
```

## 💡 **Performance Optimization**

### For Better Performance:
```bash
# Use a smaller model for faster responses
ollama pull llama3:3b

# Use more CPU threads
export OLLAMA_NUM_THREADS=8

# Use GPU if available
export OLLAMA_GPU_LAYERS=35
```

### For Lower Memory Usage:
```bash
# Use smaller models
ollama pull llama3:3b
ollama pull mistral:7b
```

## 🆘 **Troubleshooting**

### Common Issues:

1. **Ollama Not Found**
   ```bash
   # Reinstall Ollama
   curl -fsSL https://ollama.com/install.sh | sh
   ```

2. **Model Not Downloaded**
   ```bash
   # Download the model
   ollama pull llama3
   ```

3. **Port Already in Use**
   ```bash
   # Change the port in .env file
   STREAMLIT_SERVER_PORT=8502
   ```

4. **Memory Issues**
   ```bash
   # Use smaller model
   ollama pull llama3:3b
   ```

5. **Python Dependencies**
   ```bash
   # Reinstall dependencies
   pip install -r requirements_free.txt
   ```

## 🎯 **Success Checklist**

- [ ] Python 3.8+ installed
- [ ] Ollama installed and running
- [ ] LLaMA model downloaded
- [ ] RAG app files copied
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] Application runs at http://localhost:8501
- [ ] Can upload and query documents
- [ ] No internet required for operation
- [ ] All data stays local

## 🎉 **You're Ready!**

Once setup is complete, you have:
- ✅ **100% private** RAG application
- ✅ **Zero cost** operation
- ✅ **Complete control** over your data
- ✅ **No internet dependency** after setup
- ✅ **Production-ready** functionality

**Your data never leaves your machine!** 🛡️
