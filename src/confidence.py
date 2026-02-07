"""
HonestRAG - Confidence Scoring and Gating Module
Implements the core "honesty" mechanism with 3-tier confidence system.
"""

from typing import Dict, List, Tuple
import config


class ConfidenceGate:
    """Manages confidence scoring and behavioral routing."""
    
    def __init__(self):
        self.thresholds = config.CONFIDENCE_THRESHOLDS
    
    def calculate_confidence(self, similarity_scores: List[float]) -> float:
        """
        Calculate confidence score from similarity scores.
        
        Uses the MAXIMUM similarity score as the confidence metric.
        
        Rationale:
        - Conservative proxy for factual grounding
        - Assumes if at least one highly relevant chunk exists, answer can be grounded
        - Favors precision over recall (better to refuse than hallucinate)
        - Alternative approaches (mean, weighted) would be more permissive
        
        Args:
            similarity_scores: List of cosine similarity scores from retrieval (0-1 range)
            
        Returns:
            Confidence score between 0 and 1 (max of input scores)
            
        Example:
            scores = [0.92, 0.87, 0.81, 0.76, 0.68]
            confidence = 0.92  # Uses highest score
        """
        if not similarity_scores:
            return 0.0
        
        # Use max score as confidence (most relevant chunk)
        confidence = max(similarity_scores)
        return round(confidence, 3)
    
    def determine_tier(self, confidence: float) -> str:
        """
        Classify confidence into Green/Amber/Red tier.
        
        Args:
            confidence: Confidence score (0-1)
            
        Returns:
            Tier name: 'green', 'amber', or 'red'
        """
        if confidence >= self.thresholds["green"]:
            return "green"
        elif confidence >= self.thresholds["amber"]:
            return "amber"
        else:
            return "red"
    
    def should_answer(self, confidence: float) -> bool:
        """
        Determine if the system should attempt to answer.
        
        Args:
            confidence: Confidence score (0-1)
            
        Returns:
            True if confidence >= amber threshold, False otherwise
        """
        return confidence >= self.thresholds["amber"]
    
    def get_tier_info(self, tier: str) -> Dict[str, str]:
        """
        Get display information for a confidence tier.
        
        Args:
            tier: Tier name ('green', 'amber', or 'red')
            
        Returns:
            Dictionary with emoji, label, and behavior description
        """
        tier_info = {
            "green": {
                "emoji": "🟢",
                "label": "High Confidence",
                "behavior": "Full answer with citations"
            },
            "amber": {
                "emoji": "🟡",
                "label": "Moderate Confidence",
                "behavior": "Answer with verification required"
            },
            "red": {
                "emoji": "🔴",
                "label": "Low Confidence",
                "behavior": "Refusal with documentation link"
            }
        }
        return tier_info.get(tier, tier_info["red"])
    
    def format_refusal(self, question: str) -> str:
        """
        Generate a helpful refusal message.
        
        Args:
            question: The user's question
            
        Returns:
            Formatted refusal message with documentation link
        """
        return f"""🔴 **Low Confidence - Cannot Answer Reliably**

I don't have sufficient information in the FastAPI documentation to answer this question confidently.

**Your question:** {question}

**What to do:**
1. Check the official FastAPI documentation: https://fastapi.tiangolo.com/
2. Try rephrasing your question to match documented features
3. Verify the feature/API you're asking about exists in FastAPI

**Note:** I only answer questions that are clearly documented to avoid hallucinations.
"""
    
    def format_disclaimer(self, tier: str, confidence: float) -> str:
        """
        Generate disclaimer text for amber-tier responses.
        
        Args:
            tier: Confidence tier
            confidence: Confidence score
            
        Returns:
            Formatted disclaimer text
        """
        if tier == "amber":
            return f"""
⚠️ **Moderate Confidence ({confidence:.2f})** - This answer is based on available documentation, but may not be complete. Please verify against the official FastAPI docs.
"""
        return ""


def main():
    """Test the confidence gate with sample scores."""
    gate = ConfidenceGate()
    
    print("=" * 50)
    print("🧪 Testing Confidence Gate")
    print("=" * 50)
    print()
    
    # Test cases
    test_cases = [
        ([0.95, 0.87, 0.82], "Very high similarity"),
        ([0.75, 0.68, 0.62], "Moderate similarity"),
        ([0.42, 0.38, 0.31], "Low similarity"),
        ([0.55, 0.52, 0.48], "Edge case - just above amber"),
    ]
    
    for scores, description in test_cases:
        confidence = gate.calculate_confidence(scores)
        tier = gate.determine_tier(confidence)
        should_answer = gate.should_answer(confidence)
        tier_info = gate.get_tier_info(tier)
        
        print(f"📊 {description}")
        print(f"   Scores: {scores}")
        print(f"   Confidence: {confidence}")
        print(f"   Tier: {tier_info['emoji']} {tier_info['label']}")
        print(f"   Should Answer: {should_answer}")
        print(f"   Behavior: {tier_info['behavior']}")
        print()


if __name__ == "__main__":
    main()
