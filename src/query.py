"""
HonestRAG - Query and Retrieval Module
Handles user queries and semantic search over vector store.
"""

from typing import List, Dict, Tuple
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

import config


class QueryEngine:
    """Manages query embedding and semantic retrieval."""
    
    def __init__(self):
        """Initialize query engine with vector store."""
        self.embeddings = OllamaEmbeddings(
            model=config.EMBEDDING_MODEL,
            base_url=config.OLLAMA_BASE_URL
        )
        
        # Load existing vector store
        self.vector_store = Chroma(
            persist_directory=config.VECTOR_DB_DIR,
            embedding_function=self.embeddings
        )
    
    def retrieve_context(self, question: str) -> Dict:
        """
        Retrieve relevant context for a question.
        
        Args:
            question: User's question
            
        Returns:
            Dictionary containing chunks, scores, and max_score
        """
        # Perform similarity search with scores
        results = self.vector_store.similarity_search_with_score(
            question,
            k=config.TOP_K_RETRIEVAL
        )
        
        # Extract documents and scores
        chunks = []
        scores = []
        
        for doc, score in results:
            chunks.append({
                "content": doc.page_content,
                "metadata": doc.metadata,
                "score": round(score, 3)
            })
            scores.append(score)
        
        return {
            "chunks": chunks,
            "scores": scores,
            "max_score": max(scores) if scores else 0.0,
            "question": question
        }
    
    def format_context_for_llm(self, retrieval_result: Dict) -> str:
        """
        Format retrieved chunks for LLM prompt.
        
        Args:
            retrieval_result: Result from retrieve_context()
            
        Returns:
            Formatted context string
        """
        context_parts = []
        
        for i, chunk in enumerate(retrieval_result["chunks"], 1):
            source = chunk["metadata"].get("source", "Unknown")
            content = chunk["content"]
            score = chunk["score"]
            
            context_parts.append(
                f"[Source {i}: {source} (relevance: {score:.2f})]\n{content}"
            )
        
        return "\n\n---\n\n".join(context_parts)


def main():
    """Interactive query interface for testing."""
    print("=" * 50)
    print("🔍 HonestRAG - Query Engine")
    print("=" * 50)
    print()
    
    # Check if vector store exists
    import os
    if not os.path.exists(config.VECTOR_DB_DIR):
        print("❌ Vector store not found!")
        print("   Please run: python src/ingest.py")
        return
    
    print("Initializing query engine...")
    engine = QueryEngine()
    print("✅ Ready!\n")
    
    # Interactive loop
    print("Ask questions about FastAPI (or 'quit' to exit):")
    print("-" * 50)
    
    while True:
        question = input("\n❓ Your question: ").strip()
        
        if question.lower() in ['quit', 'exit', 'q']:
            print("\n👋 Goodbye!")
            break
        
        if not question:
            continue
        
        print("\n🔍 Retrieving context...")
        result = engine.retrieve_context(question)
        
        print(f"\n📊 Retrieved {len(result['chunks'])} chunks")
        print(f"   Max similarity score: {result['max_score']:.3f}")
        print("\n📄 Top results:")
        
        for i, chunk in enumerate(result['chunks'][:3], 1):
            preview = chunk['content'][:150].replace('\n', ' ')
            print(f"\n   {i}. [{chunk['metadata']['source']}] (score: {chunk['score']:.3f})")
            print(f"      {preview}...")


if __name__ == "__main__":
    main()
