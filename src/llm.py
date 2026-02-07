"""
HonestRAG - LLM Generation Module
Generates grounded responses using retrieved context.
"""

from typing import Dict
import requests
import json

import config
from confidence import ConfidenceGate


class GroundedLLM:
    """Manages LLM generation with strict grounding constraints."""
    
    def __init__(self):
        self.confidence_gate = ConfidenceGate()
        self.model = config.LLM_MODEL
        self.base_url = config.OLLAMA_BASE_URL
    
    def create_grounded_prompt(self, question: str, context: str, tier: str) -> str:
        """
        Create a prompt that enforces grounding.
        
        Args:
            question: User's question
            context: Retrieved documentation context
            tier: Confidence tier ('green' or 'amber')
            
        Returns:
            Complete prompt for LLM
        """
        system_prompt = """You are a documentation assistant for FastAPI.

STRICT RULES:
1. Answer ONLY using the provided context below
2. If the context doesn't fully answer the question, say "The documentation doesn't provide complete information on this"
3. NEVER invent APIs, methods, parameters, or features
4. Always cite which source the information comes from
5. Be concise and accurate

If you're unsure or the context is insufficient, admit it clearly."""

        user_prompt = f"""Context from FastAPI documentation:

{context}

---

Question: {question}

Answer based ONLY on the context above:"""

        return f"{system_prompt}\n\n{user_prompt}"
    
    def generate_answer(self, question: str, context: str, tier: str, confidence: float, chunks: list = None) -> str:
        """
        Generate a grounded answer using Ollama.
        
        Args:
            question: User's question
            context: Retrieved context
            tier: Confidence tier
            confidence: Confidence score
            chunks: List of retrieved chunks with metadata (for citations)
            
        Returns:
            Generated answer with citations and disclaimers
        """
        # Create prompt
        prompt = self.create_grounded_prompt(question, context, tier)
        
        # Call Ollama API
        try:
            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.1,  # Low temperature for factual responses
                        "top_p": 0.9
                    }
                },
                timeout=60
            )
            response.raise_for_status()
            
            result = response.json()
            answer = result.get("response", "").strip()
            
            # Format with citations and disclaimer
            formatted_answer = self.format_response(answer, tier, confidence, chunks)
            
            return formatted_answer
            
        except requests.exceptions.RequestException as e:
            return f"❌ Error generating response: {e}\n\nMake sure Ollama is running: `ollama serve`"
    
    def format_citations(self, chunks: list) -> str:
        """
        Format citations with standardized contract.
        
        Citation Format: Source File | Section: Name | Chunk: ID
        Example: path-params.md | Section: Path Parameters | Chunk: 3
        
        Args:
            chunks: List of chunk dictionaries with metadata
            
        Returns:
            Formatted citation string
        """
        if not chunks:
            return ""
        
        citations = []
        for i, chunk in enumerate(chunks[:3], 1):  # Top 3 sources
            source = chunk.get("metadata", {}).get("source", "Unknown")
            # Extract section from content (first line if it's a header)
            content_preview = chunk.get("content", "")[:100]
            section = "Documentation"  # Default
            if content_preview.startswith("#"):
                section = content_preview.split("\n")[0].replace("#", "").strip()
            
            citations.append(f"{i}. `{source} | Section: {section} | Chunk: {i}`")
        
        return "\n".join(citations)
    
    def format_response(self, answer: str, tier: str, confidence: float, chunks: list = None) -> str:
        """
        Format the response with appropriate disclaimers, citations, and styling.
        
        Args:
            answer: Raw LLM answer
            tier: Confidence tier
            confidence: Confidence score
            chunks: Retrieved chunks for citation
            
        Returns:
            Formatted response
        """
        tier_info = self.confidence_gate.get_tier_info(tier)
        
        # Build response
        parts = []
        
        # Add tier indicator
        parts.append(f"{tier_info['emoji']} **{tier_info['label']}** (confidence: {confidence:.2f})")
        parts.append("")
        
        # Add disclaimer for amber tier
        if tier == "amber":
            parts.append(f"⚠️ **Verification Required** - This answer is based on available documentation but may not be complete. Please verify against the official FastAPI docs.")
            parts.append("")
        
        # Add answer
        parts.append(answer)
        parts.append("")
        
        # Add citations
        if chunks:
            parts.append("**Sources:**")
            parts.append(self.format_citations(chunks))
            parts.append("")
        
        # Add footer
        parts.append("---")
        parts.append("*Answer generated from FastAPI documentation*")
        
        return "\n".join(parts)


def main():
    """Test LLM generation with sample context."""
    print("=" * 50)
    print("🤖 Testing Grounded LLM")
    print("=" * 50)
    print()
    
    llm = GroundedLLM()
    
    # Sample context
    sample_context = """[Source 1: first-steps.md (relevance: 0.92)]
FastAPI is a modern, fast (high-performance), web framework for building APIs with Python 3.7+ based on standard Python type hints.

To create a simple API:

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello World"}
```

The `@app.get("/")` decorator tells FastAPI that the function below handles requests that go to the path `/` using a GET operation."""
    
    sample_question = "How do I create a simple GET endpoint in FastAPI?"
    
    print("📝 Sample Question:", sample_question)
    print("\n🔍 Using sample context from documentation")
    print("\n🤖 Generating answer...\n")
    
    answer = llm.generate_answer(
        question=sample_question,
        context=sample_context,
        tier="green",
        confidence=0.92
    )
    
    print(answer)


if __name__ == "__main__":
    main()
