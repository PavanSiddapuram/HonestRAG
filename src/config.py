"""
HonestRAG Configuration Module
Centralized configuration for RAG system parameters.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Ollama Configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
LLM_MODEL = os.getenv("LLM_MODEL", "llama3.2:3b")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "nomic-embed-text")

# Document Processing
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "500"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "50"))

# Retrieval Configuration
TOP_K_RETRIEVAL = int(os.getenv("TOP_K_RETRIEVAL", "5"))

# Confidence Thresholds
CONFIDENCE_THRESHOLDS = {
    "green": float(os.getenv("CONFIDENCE_GREEN", "0.80")),
    "amber": float(os.getenv("CONFIDENCE_AMBER", "0.50"))
}

# Paths
DATA_DIR = "data"
VECTOR_DB_DIR = "vector_db"

# FastAPI Documentation URLs
FASTAPI_DOCS_URLS = [
    "https://raw.githubusercontent.com/tiangolo/fastapi/master/docs/en/docs/tutorial/first-steps.md",
    "https://raw.githubusercontent.com/tiangolo/fastapi/master/docs/en/docs/tutorial/path-params.md",
    "https://raw.githubusercontent.com/tiangolo/fastapi/master/docs/en/docs/tutorial/query-params.md",
    "https://raw.githubusercontent.com/tiangolo/fastapi/master/docs/en/docs/tutorial/body.md",
    "https://raw.githubusercontent.com/tiangolo/fastapi/master/docs/en/docs/tutorial/dependencies/index.md",
]

def print_config():
    """Print current configuration for debugging."""
    print("=== HonestRAG Configuration ===")
    print(f"LLM Model: {LLM_MODEL}")
    print(f"Embedding Model: {EMBEDDING_MODEL}")
    print(f"Chunk Size: {CHUNK_SIZE}")
    print(f"Chunk Overlap: {CHUNK_OVERLAP}")
    print(f"Top-K Retrieval: {TOP_K_RETRIEVAL}")
    print(f"Confidence Thresholds: {CONFIDENCE_THRESHOLDS}")
    print("=" * 30)

if __name__ == "__main__":
    print_config()
