"""
HonestRAG - Documentation-Grounded AI Assistant
A retrieval-first LLM system with explicit confidence gating.
"""

__version__ = "1.0.0"
__author__ = "Pavan Siddapuram"

from .confidence import ConfidenceGate
from .query import QueryEngine
from .llm import GroundedLLM

__all__ = ["ConfidenceGate", "QueryEngine", "GroundedLLM"]
