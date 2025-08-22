FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements_free.txt .
RUN pip install --no-cache-dir -r requirements_free.txt

# Copy application code
COPY local_rag_streamlit_app_opensource.py .

# Create necessary directories
RUN mkdir -p data chroma_db

# Expose port
EXPOSE 8501

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8501/_stcore/health || exit 1

# Run the application
CMD ["streamlit", "run", "local_rag_streamlit_app_opensource.py", "--server.port=8501", "--server.address=0.0.0.0"]
