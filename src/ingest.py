"""
HonestRAG - Document Ingestion Pipeline
Downloads, chunks, embeds, and stores FastAPI documentation.
"""

import os
import requests
from pathlib import Path
from typing import List, Dict
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

import config


def download_fastapi_docs() -> None:
    """Download FastAPI documentation from GitHub."""
    print("📥 Downloading FastAPI documentation...")
    
    os.makedirs(config.DATA_DIR, exist_ok=True)
    
    for i, url in enumerate(config.FASTAPI_DOCS_URLS, 1):
        filename = url.split("/")[-1]
        filepath = os.path.join(config.DATA_DIR, filename)
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(response.text)
            
            print(f"  ✓ Downloaded {filename} ({len(response.text)} chars)")
        except Exception as e:
            print(f"  ✗ Failed to download {filename}: {e}")
    
    print(f"✅ Downloaded {i} documentation files\n")


def load_documents() -> List[Document]:
    """Load markdown documents from data directory."""
    print("📄 Loading documents...")
    
    documents = []
    data_path = Path(config.DATA_DIR)
    
    for filepath in data_path.glob("*.md"):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Create LangChain Document with metadata
        doc = Document(
            page_content=content,
            metadata={
                "source": filepath.name,
                "path": str(filepath)
            }
        )
        documents.append(doc)
        print(f"  ✓ Loaded {filepath.name} ({len(content)} chars)")
    
    print(f"✅ Loaded {len(documents)} documents\n")
    return documents


def chunk_documents(documents: List[Document]) -> List[Document]:
    """Split documents into chunks with overlap."""
    print(f"✂️  Chunking documents (size={config.CHUNK_SIZE}, overlap={config.CHUNK_OVERLAP})...")
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.CHUNK_SIZE,
        chunk_overlap=config.CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    
    chunks = text_splitter.split_documents(documents)
    
    print(f"✅ Created {len(chunks)} chunks\n")
    
    # Show sample chunks
    print("📋 Sample chunks:")
    for i, chunk in enumerate(chunks[:3], 1):
        preview = chunk.page_content[:100].replace('\n', ' ')
        print(f"  {i}. [{chunk.metadata['source']}] {preview}...")
    print()
    
    return chunks


def create_vector_store(chunks: List[Document]) -> Chroma:
    """Create and persist vector store with embeddings."""
    print(f"🧮 Generating embeddings using {config.EMBEDDING_MODEL}...")
    print("   (This may take a minute on first run...)\n")
    
    # Initialize Ollama embeddings
    embeddings = OllamaEmbeddings(
        model=config.EMBEDDING_MODEL,
        base_url=config.OLLAMA_BASE_URL
    )
    
    # Create vector store
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=config.VECTOR_DB_DIR
    )
    
    print(f"✅ Vector store created with {len(chunks)} embeddings")
    print(f"📁 Persisted to: {config.VECTOR_DB_DIR}\n")
    
    return vector_store


def main():
    """Run the complete ingestion pipeline."""
    print("=" * 50)
    print("🚀 HonestRAG - Document Ingestion Pipeline")
    print("=" * 50)
    print()
    
    # Step 1: Download documentation
    download_fastapi_docs()
    
    # Step 2: Load documents
    documents = load_documents()
    
    if not documents:
        print("❌ No documents found. Exiting.")
        return
    
    # Step 3: Chunk documents
    chunks = chunk_documents(documents)
    
    # Step 4: Create vector store
    vector_store = create_vector_store(chunks)
    
    print("=" * 50)
    print("✅ Ingestion Complete!")
    print("=" * 50)
    print()
    print("Next steps:")
    print("  1. Run queries: python src/query.py")
    print("  2. Test evaluation: python tests/golden_questions.py")
    print()


if __name__ == "__main__":
    main()
