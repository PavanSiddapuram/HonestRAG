"""
HonestRAG - Main Application
Orchestrates the complete RAG pipeline with confidence gating.
"""

import sys
from query import QueryEngine
from confidence import ConfidenceGate
from llm import GroundedLLM
import config


class HonestRAG:
    """Main application orchestrating the RAG pipeline."""
    
    def __init__(self):
        """Initialize all components."""
        print("🚀 Initializing HonestRAG...")
        self.query_engine = QueryEngine()
        self.confidence_gate = ConfidenceGate()
        self.llm = GroundedLLM()
        print("✅ Ready!\n")
    
    def ask(self, question: str) -> str:
        """
        Process a question through the complete RAG pipeline.
        
        Args:
            question: User's question
            
        Returns:
            Final response (answer or refusal)
        """
        print(f"❓ Question: {question}\n")
        
        # Step 1: Retrieve context
        print("🔍 Retrieving relevant documentation...")
        retrieval_result = self.query_engine.retrieve_context(question)
        
        # Step 2: Calculate confidence
        confidence = self.confidence_gate.calculate_confidence(retrieval_result["scores"])
        tier = self.confidence_gate.determine_tier(confidence)
        
        print(f"📊 Confidence: {confidence:.3f} ({tier.upper()})")
        print(f"   Retrieved {len(retrieval_result['chunks'])} chunks\n")
        
        # Step 3: Confidence gating
        if tier == "red":
            # Refuse to answer
            print("🔴 Confidence too low - refusing to answer\n")
            return self.confidence_gate.format_refusal(question)
        
        # Step 4: Generate grounded answer
        print("🤖 Generating grounded answer...\n")
        context = self.query_engine.format_context_for_llm(retrieval_result)
        answer = self.llm.generate_answer(
            question, 
            context, 
            tier, 
            confidence,
            chunks=retrieval_result["chunks"]  # Pass chunks for citations
        )
        
        return answer


def main():
    """Interactive CLI interface."""
    print("=" * 60)
    print("🎯 HonestRAG - Documentation-Grounded AI Assistant")
    print("=" * 60)
    print()
    
    # Check if vector store exists
    import os
    if not os.path.exists(config.VECTOR_DB_DIR):
        print("❌ Vector store not found!")
        print("   Please run ingestion first: python src/ingest.py")
        return
    
    # Initialize system
    rag = HonestRAG()
    
    # Interactive mode or single question
    if len(sys.argv) > 1:
        # Single question mode
        question = " ".join(sys.argv[1:])
        answer = rag.ask(question)
        print("=" * 60)
        print(answer)
        print("=" * 60)
    else:
        # Interactive mode
        print("Ask questions about FastAPI (or 'quit' to exit)")
        print("-" * 60)
        
        while True:
            try:
                question = input("\n💬 Your question: ").strip()
                
                if question.lower() in ['quit', 'exit', 'q']:
                    print("\n👋 Goodbye!")
                    break
                
                if not question:
                    continue
                
                print()
                answer = rag.ask(question)
                
                print("\n" + "=" * 60)
                print(answer)
                print("=" * 60)
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")


if __name__ == "__main__":
    main()
