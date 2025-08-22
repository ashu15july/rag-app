#!/usr/bin/env python3
"""
Open Source RAG Streamlit App
Uses only free LLM providers and open source models - No costs involved!
"""

import os
import re
import streamlit as st
from pathlib import Path
from typing import List, Optional
import json
from datetime import datetime

# LangChain imports
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import (
    PyPDFLoader, Docx2txtLoader, CSVLoader, TextLoader
)

# Configuration
DATA_DIR = "./data"
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
SEARCH_K = 8

# Open Source LLM Configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")  # ollama, huggingface_free, openai_free
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
HUGGINGFACE_API_KEY = os.getenv("HUGGINGFACE_API_KEY", "")  # Free tier available
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")  # Free tier available

# Initialize session state
if "vectorstores" not in st.session_state:
    st.session_state.vectorstores = {}
if "processed_documents" not in st.session_state:
    st.session_state.processed_documents = set()

@st.cache_resource
def get_embeddings_model():
    """Cache the embeddings model for faster loading - Open source ready"""
    try:
        from langchain_community.embeddings import HuggingFaceEmbeddings
        return HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            model_kwargs={'device': 'cpu'}
        )
    except Exception as e:
        st.error(f"Error loading embeddings model: {str(e)}")
        # Final fallback: Simple embeddings
        class SimpleEmbeddings:
            def embed_documents(self, texts):
                import hashlib
                embeddings = []
                for text in texts:
                    hash_obj = hashlib.md5(text.encode())
                    embedding = []
                    for i in range(384):  # Ensure 384 dimensions
                        hash_val = int(hash_obj.hexdigest()[i % 32], 16)
                        embedding.append(float(hash_val) / 255.0)
                    embeddings.append(embedding)
                return embeddings
            
            def embed_query(self, text):
                return self.embed_documents([text])[0]
        
        return SimpleEmbeddings()

@st.cache_resource
def get_llm_model():
    """Cache the LLM model for faster loading - Open source with free providers"""
    try:
        if LLM_PROVIDER == "ollama":
            from langchain_community.llms import Ollama
            return Ollama(
                model="llama3",
                temperature=0.1,
                num_ctx=4096,
                num_thread=4,
                base_url=OLLAMA_BASE_URL
            )
        
        elif LLM_PROVIDER == "huggingface_free":
            # Use free HuggingFace models
            from langchain_community.llms import HuggingFaceEndpoint
            return HuggingFaceEndpoint(
                repo_id="microsoft/DialoGPT-medium",  # Free model
                task="text-generation",
                temperature=0.1,
                huggingfacehub_api_token=HUGGINGFACE_API_KEY if HUGGINGFACE_API_KEY else None
            )
        
        elif LLM_PROVIDER == "openai_free":
            if not OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY environment variable is required for free tier")
            from langchain_openai import ChatOpenAI
            return ChatOpenAI(
                model="gpt-3.5-turbo",  # Free tier model
                temperature=0.1,
                openai_api_key=OPENAI_API_KEY
            )
        
        elif LLM_PROVIDER == "local_llm":
            # Use local models with transformers
            from langchain_community.llms import HuggingFacePipeline
            from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
            
            model_name = "microsoft/DialoGPT-small"  # Small, free model
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            model = AutoModelForCausalLM.from_pretrained(model_name)
            
            pipe = pipeline(
                "text-generation",
                model=model,
                tokenizer=tokenizer,
                max_length=512,
                temperature=0.1,
                do_sample=True
            )
            
            return HuggingFacePipeline(pipeline=pipe)
        
        else:
            raise ValueError(f"Unsupported LLM provider: {LLM_PROVIDER}")
    
    except Exception as e:
        st.error(f"Error loading LLM model: {str(e)}")
        return None

def create_data_directory():
    """Create data directory if it doesn't exist"""
    Path(DATA_DIR).mkdir(exist_ok=True)
    return DATA_DIR

def get_document_loader(file_path: str):
    """Get appropriate document loader based on file extension"""
    file_extension = Path(file_path).suffix.lower()
    
    if file_extension == '.pdf':
        try:
            return PyPDFLoader(file_path)
        except Exception as e:
            st.warning(f"PyPDFLoader failed for {Path(file_path).name}, trying alternative method...")
            try:
                from langchain_community.document_loaders import UnstructuredPDFLoader
                return UnstructuredPDFLoader(file_path)
            except Exception as e2:
                st.error(f"Both PDF loaders failed for {Path(file_path).name}: {str(e2)}")
                raise e2
    elif file_extension == '.docx':
        return Docx2txtLoader(file_path)
    elif file_extension in ['.xlsx', '.xls']:
        import pandas as pd
        from langchain.schema import Document
        
        try:
            if file_extension == '.xlsx':
                df = pd.read_excel(file_path, engine='openpyxl')
            else:
                df = pd.read_excel(file_path, engine='xlrd')
            
            text_content = df.to_string(index=False)
            return [Document(page_content=text_content, metadata={"source": file_path})]
        except Exception as pandas_error:
            st.error(f"Error reading Excel file with pandas: {str(pandas_error)}")
            raise pandas_error
    elif file_extension == '.csv':
        return CSVLoader(file_path)
    elif file_extension == '.txt':
        return TextLoader(file_path)
    else:
        raise ValueError(f"Unsupported file type: {file_extension}")

def get_available_contexts():
    """Get list of available contexts (subfolders) in data directory"""
    contexts = []
    if os.path.exists(DATA_DIR):
        for item in os.listdir(DATA_DIR):
            item_path = os.path.join(DATA_DIR, item)
            if os.path.isdir(item_path):
                contexts.append(item)
    return sorted(contexts)

def get_files_in_context(context_name: str):
    """Get all supported files in a specific context folder"""
    context_path = os.path.join(DATA_DIR, context_name)
    files = []
    
    if os.path.exists(context_path):
        for file in os.listdir(context_path):
            if file.lower().endswith(('.pdf', '.docx', '.xlsx', '.xls', '.csv', '.txt')):
                files.append(os.path.join(context_path, file))
    
    return files

def extract_salary_info(text):
    """Extract salary information from text using regex patterns"""
    salary_patterns = [
        r'\$[\d,]+(?:\.\d{2})?',  # $50,000 or $50,000.00
        r'[\d,]+(?:\.\d{2})?\s*(?:USD|EUR|GBP|INR)',  # 50,000 USD
        r'(?:salary|compensation|pay|wage).*?[\d,]+(?:\.\d{2})?',  # salary 50,000
        r'[\d,]+(?:\.\d{2})?\s*(?:per\s+year|annually|yearly)',  # 50,000 per year
        r'(?:€|£|₹)\s*[\d,]+(?:\.\d{2})?',  # €50,000
        r'[\d,]+(?:\.\d{2})?\s*(?:lakh|lac)',  # 15 lakh
        r'[\d,]+(?:\.\d{2})?\s*(?:thousand|k)',  # 50k
    ]
    
    found_salaries = []
    for pattern in salary_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        found_salaries.extend(matches)
    
    return found_salaries

def load_documents():
    """Load all documents from all contexts"""
    documents = []
    contexts = get_available_contexts()
    
    if not contexts:
        st.warning("No document folders found. Please create folders and upload documents first.")
        return documents
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    total_files = sum(len(get_files_in_context(context)) for context in contexts)
    processed_files = 0
    
    for context in contexts:
        files = get_files_in_context(context)
        
        for file_path in files:
            try:
                status_text.text(f"Loading {Path(file_path).name}...")
                
                if file_path in st.session_state.processed_documents:
                    continue
                
                loader = get_document_loader(file_path)
                
                if isinstance(loader, list):
                    docs = loader
                else:
                    docs = loader.load()
                
                # Extract salary information
                salary_info = []
                for doc in docs:
                    salary_info.extend(extract_salary_info(doc.page_content))
                
                # Add metadata
                for doc in docs:
                    doc.metadata.update({
                        "source": file_path,
                        "filename": Path(file_path).name,
                        "file_type": Path(file_path).suffix.lower(),
                        "context": Path(file_path).parent.name,
                        "salary_info": ", ".join(salary_info) if salary_info else "None",
                        "has_salary": len(salary_info) > 0
                    })
                
                documents.extend(docs)
                st.session_state.processed_documents.add(file_path)
                
                processed_files += 1
                progress_bar.progress(processed_files / total_files)
                
            except Exception as e:
                st.error(f"Error loading {Path(file_path).name}: {str(e)}")
                processed_files += 1
                progress_bar.progress(processed_files / total_files)
    
    progress_bar.empty()
    status_text.empty()
    
    return documents

def split_documents(documents: List[Document]):
    """Split documents into chunks"""
    if not documents:
        return []
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
    )
    
    chunks = text_splitter.split_documents(documents)
    
    # Add chunk-specific metadata
    for i, chunk in enumerate(chunks):
        chunk_salary_info = extract_salary_info(chunk.page_content)
        chunk.metadata.update({
            "chunk_id": i,
            "chunk_type": "optimized",
            "chunk_size": len(chunk.page_content),
            "document_identifier": chunk.metadata.get('filename', 'Unknown'),
            "salary_info": ", ".join(chunk_salary_info) if chunk_salary_info else "None",
            "has_salary": len(chunk_salary_info) > 0
        })
    
    return chunks

def create_vectorstore(documents: List[Document], context_name: str = "all_documents"):
    """Create vector store from documents"""
    if not documents:
        st.error("No documents to process")
        return None
    
    try:
        embeddings = get_embeddings_model()
        persist_dir = f"./chroma_db/{context_name}"
        
        # Ensure persist directory exists
        os.makedirs(persist_dir, exist_ok=True)
        
        # Manually filter metadata to ensure only simple types
        filtered_documents = []
        for doc in documents:
            filtered_metadata = {}
            for key, value in doc.metadata.items():
                if isinstance(value, (str, int, float, bool)) or value is None:
                    filtered_metadata[key] = value
                elif isinstance(value, list):
                    filtered_metadata[key] = ", ".join(str(item) for item in value) if value else "None"
                elif isinstance(value, dict):
                    filtered_metadata[key] = str(value)
                else:
                    filtered_metadata[key] = str(value)
            
            filtered_doc = Document(
                page_content=doc.page_content,
                metadata=filtered_metadata
            )
            filtered_documents.append(filtered_doc)
        
        vectorstore = Chroma.from_documents(
            documents=filtered_documents,
            embedding=embeddings,
            persist_directory=persist_dir,
            collection_metadata={"hnsw:space": "cosine"}
        )
        
        return vectorstore
    
    except Exception as e:
        st.error(f"Error creating vector store: {str(e)}")
        return None

def load_existing_vectorstore(context_name: str):
    """Load existing vector store if it exists"""
    try:
        persist_dir = f"./chroma_db/{context_name}"
        if os.path.exists(persist_dir):
            embeddings = get_embeddings_model()
            vectorstore = Chroma(
                persist_directory=persist_dir,
                embedding_function=embeddings
            )
            return vectorstore
    except Exception as e:
        st.error(f"Error loading existing vector store: {str(e)}")
    return None

def setup_qa_chain(vectorstore):
    """Setup QA chain with the vector store"""
    if not vectorstore:
        return None
    
    try:
        llm = get_llm_model()
        if not llm:
            st.error("Failed to load LLM model")
            return None
        
        qa_chain = RetrievalQA.from_chain_type(
            llm=llm,
            chain_type="stuff",
            retriever=vectorstore.as_retriever(
                search_type="similarity",
                search_kwargs={"k": SEARCH_K}
            ),
            return_source_documents=True,
        )
        
        return qa_chain
    
    except Exception as e:
        st.error(f"Error setting up QA chain: {str(e)}")
        return None

def main():
    st.set_page_config(
        page_title="Open Source RAG App",
        page_icon="🆓",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🆓 Open Source RAG Application")
    st.markdown("**Retrieval-Augmented Generation with Free LLM Providers - Zero Cost!**")
    
    # Sidebar configuration
    st.sidebar.header("⚙️ Configuration")
    
    # LLM Provider Selection
    st.sidebar.subheader("Free LLM Provider")
    current_provider = st.sidebar.selectbox(
        "Select Free LLM Provider",
        ["ollama", "huggingface_free", "openai_free", "local_llm"],
        index=0,
        help="All options are completely free!"
    )
    
    if current_provider != LLM_PROVIDER:
        st.sidebar.warning(f"Provider changed to {current_provider}. Restart app to apply changes.")
    
    # Provider-specific settings
    if current_provider == "ollama":
        st.sidebar.text_input("Ollama Base URL", value=OLLAMA_BASE_URL, key="ollama_url")
        st.sidebar.info("💡 **Ollama**: Free local LLM - Download from ollama.com")
    elif current_provider == "huggingface_free":
        st.sidebar.text_input("HuggingFace API Key (Optional)", value=HUGGINGFACE_API_KEY, type="password", key="hf_key")
        st.sidebar.info("💡 **HuggingFace**: Free tier available - Get key at huggingface.co")
    elif current_provider == "openai_free":
        st.sidebar.text_input("OpenAI API Key (Free Tier)", value=OPENAI_API_KEY, type="password", key="openai_key")
        st.sidebar.info("💡 **OpenAI**: Free tier with $5 credit - Get key at openai.com")
    elif current_provider == "local_llm":
        st.sidebar.info("💡 **Local LLM**: Runs completely offline - No API key needed!")
    
    # Document Management
    st.sidebar.header("📁 Document Management")
    
    # Create new folder
    new_folder = st.sidebar.text_input("Create New Folder", placeholder="e.g., offers, resumes")
    if st.sidebar.button("Create Folder"):
        if new_folder:
            folder_path = os.path.join(DATA_DIR, new_folder)
            os.makedirs(folder_path, exist_ok=True)
            st.sidebar.success(f"Created folder: {new_folder}")
            st.rerun()
    
    # File upload
    st.sidebar.subheader("Upload Documents")
    uploaded_files = st.sidebar.file_uploader(
        "Choose files",
        type=['pdf', 'docx', 'xlsx', 'xls', 'csv', 'txt'],
        accept_multiple_files=True
    )
    
    if uploaded_files:
        # Select target folder
        contexts = get_available_contexts()
        if contexts:
            target_folder = st.sidebar.selectbox("Select target folder", contexts)
            
            if st.sidebar.button("Upload Files"):
                for uploaded_file in uploaded_files:
                    file_path = os.path.join(DATA_DIR, target_folder, uploaded_file.name)
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    st.sidebar.success(f"Uploaded: {uploaded_file.name}")
                st.rerun()
        else:
            st.sidebar.warning("Please create a folder first")
    
    # Main content
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📄 Document Processing")
        
        if st.button("🚀 Process All Documents", type="primary"):
            with st.spinner("Processing documents..."):
                documents = load_documents()
                
                if documents:
                    st.success(f"✅ Loaded {len(documents)} documents")
                    
                    with st.spinner("Splitting documents..."):
                        chunks = split_documents(documents)
                        st.success(f"✅ Created {len(chunks)} chunks")
                    
                    with st.spinner("Creating vector store..."):
                        vectorstore = create_vectorstore(chunks)
                        
                        if vectorstore:
                            st.session_state.vectorstores["all_documents"] = vectorstore
                            st.success("✅ Vector store created successfully!")
                        else:
                            st.error("❌ Failed to create vector store")
                else:
                    st.warning("No documents found to process")
        
        # Try to load existing vector store
        if "all_documents" not in st.session_state.vectorstores:
            existing_vectorstore = load_existing_vectorstore("all_documents")
            if existing_vectorstore:
                st.session_state.vectorstores["all_documents"] = existing_vectorstore
                st.success("✅ Loaded existing vector store!")
    
    with col2:
        st.header("📊 Status")
        
        # Document count
        contexts = get_available_contexts()
        if contexts:
            total_files = sum(len(get_files_in_context(context)) for context in contexts)
            st.metric("Total Documents", total_files)
            
            for context in contexts:
                files = get_files_in_context(context)
                st.metric(f"📁 {context}", len(files))
        else:
            st.info("No document folders found")
        
        # Vector store status
        if "all_documents" in st.session_state.vectorstores:
            st.success("✅ Vector store ready")
        else:
            st.warning("⚠️ Vector store not ready")
        
        # Cost status
        st.header("💰 Cost Status")
        st.success("🆓 **100% FREE** - No costs involved!")
        st.info(f"Using: {current_provider.replace('_', ' ').title()}")
    
    # Query Interface
    st.header("🔍 Query Your Documents")
    
    if "all_documents" not in st.session_state.vectorstores:
        st.warning("Please process documents first")
    else:
        # Collection selection
        available_collections = list(st.session_state.vectorstores.keys())
        selected_collection = st.selectbox("Select Collection", available_collections)
        
        # Query input
        query = st.text_input("Ask a question about your documents:", placeholder="e.g., How much salary is EPAM offering?")
        
        if st.button("🔍 Search", type="primary") and query:
            with st.spinner("Searching..."):
                vectorstore = st.session_state.vectorstores[selected_collection]
                qa_chain = setup_qa_chain(vectorstore)
                
                if qa_chain:
                    try:
                        # Create context prompt for better salary extraction
                        context_prompt = f"""
                        Based on the provided documents, answer the following question: {query}
                        
                        If the question is about salary, compensation, or pay, please:
                        1. Extract and mention specific salary amounts
                        2. Include currency information
                        3. Specify if it's annual, monthly, or other period
                        4. Mention the company name if available
                        
                        If no specific salary information is found, clearly state that.
                        """
                        
                        result = qa_chain({"query": context_prompt})
                        
                        # Display answer
                        st.subheader("💡 Answer")
                        st.write(result["result"])
                        
                        # Display source documents
                        if result.get("source_documents"):
                            st.subheader("📄 Source Documents")
                            for i, doc in enumerate(result["source_documents"]):
                                with st.expander(f"Source {i+1}: {doc.metadata.get('filename', 'Unknown')}"):
                                    st.write(f"**Context:** {doc.metadata.get('context', 'Unknown')}")
                                    st.write(f"**Content:** {doc.page_content[:500]}...")
                                    
                                    # Show salary info if available
                                    salary_info = doc.metadata.get('salary_info', 'None')
                                    if salary_info != 'None':
                                        st.write(f"**💰 Salary Info:** {salary_info}")
                        
                    except Exception as e:
                        st.error(f"Error during query: {str(e)}")
                else:
                    st.error("Failed to setup QA chain")
    
    # Footer
    st.markdown("---")
    st.markdown("**🆓 Open Source RAG App** - Built with Streamlit, LangChain, and ChromaDB")
    st.markdown(f"*Free LLM Provider: {current_provider.replace('_', ' ').title()}*")
    st.markdown("**💡 This application is completely free to use!**")

if __name__ == "__main__":
    main()
