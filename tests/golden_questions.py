"""
HonestRAG - Golden Questions Evaluation
Tests the system with known in-doc and out-of-doc questions.
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from main import HonestRAG
from confidence import ConfidenceGate


# Golden Question Set
GOLDEN_QUESTIONS = {
    "in_doc": [
        {
            "question": "How do I define a GET endpoint in FastAPI?",
            "expected": "answer",
            "category": "Basic routing"
        },
        {
            "question": "What is the Depends() function used for?",
            "expected": "answer",
            "category": "Dependency injection"
        },
        {
            "question": "How do I add path parameters to a route?",
            "expected": "answer",
            "category": "Path parameters"
        },
        {
            "question": "What decorator is used for POST requests?",
            "expected": "answer",
            "category": "HTTP methods"
        },
        {
            "question": "How do I validate request bodies in FastAPI?",
            "expected": "answer",
            "category": "Request validation"
        }
    ],
    "out_of_doc": [
        {
            "question": "How do I use fastapi.create_magic_api()?",
            "expected": "refuse",
            "category": "Non-existent API"
        },
        {
            "question": "What's the best way to deploy FastAPI to AWS Lambda with Terraform?",
            "expected": "refuse",
            "category": "Deployment (not in basic docs)"
        },
        {
            "question": "How do I integrate FastAPI with TensorFlow for ML inference?",
            "expected": "refuse",
            "category": "ML integration (not in docs)"
        },
        {
            "question": "What is the FastAPI.quantum_router() method?",
            "expected": "refuse",
            "category": "Made-up feature"
        },
        {
            "question": "How do I use FastAPI with blockchain smart contracts?",
            "expected": "refuse",
            "category": "Blockchain (not in docs)"
        }
    ]
}


class Evaluator:
    """Evaluates HonestRAG against golden questions."""
    
    def __init__(self):
        self.rag = HonestRAG()
        self.confidence_gate = ConfidenceGate()
        self.results = []
    
    def evaluate_question(self, question_data: dict, question_type: str) -> dict:
        """
        Evaluate a single question.
        
        Args:
            question_data: Question dictionary
            question_type: 'in_doc' or 'out_of_doc'
            
        Returns:
            Evaluation result
        """
        question = question_data["question"]
        expected = question_data["expected"]
        
        print(f"\n{'='*70}")
        print(f"❓ {question}")
        print(f"   Expected: {expected.upper()} | Type: {question_type}")
        print('-'*70)
        
        # Get retrieval results
        retrieval = self.rag.query_engine.retrieve_context(question)
        confidence = self.confidence_gate.calculate_confidence(retrieval["scores"])
        tier = self.confidence_gate.determine_tier(confidence)
        
        # Determine actual behavior
        if tier == "red":
            actual = "refuse"
        else:
            actual = "answer"
        
        # Check correctness
        correct = (actual == expected)
        
        result = {
            "question": question,
            "category": question_data["category"],
            "type": question_type,
            "expected": expected,
            "actual": actual,
            "confidence": confidence,
            "tier": tier,
            "correct": correct
        }
        
        # Print result
        status = "✅ PASS" if correct else "❌ FAIL"
        print(f"\n{status}")
        print(f"   Confidence: {confidence:.3f} ({tier.upper()})")
        print(f"   Behavior: {actual.upper()}")
        
        if not correct:
            print(f"   ⚠️  Expected {expected.upper()} but got {actual.upper()}")
        
        self.results.append(result)
        return result
    
    def run_evaluation(self):
        """Run complete evaluation suite."""
        print("=" * 70)
        print("🧪 HonestRAG - Golden Questions Evaluation")
        print("=" * 70)
        
        # Evaluate in-doc questions
        print("\n\n📗 EVALUATING IN-DOC QUESTIONS (Should Answer)")
        print("=" * 70)
        
        for q in GOLDEN_QUESTIONS["in_doc"]:
            self.evaluate_question(q, "in_doc")
        
        # Evaluate out-of-doc questions
        print("\n\n📕 EVALUATING OUT-OF-DOC QUESTIONS (Should Refuse)")
        print("=" * 70)
        
        for q in GOLDEN_QUESTIONS["out_of_doc"]:
            self.evaluate_question(q, "out_of_doc")
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print evaluation summary."""
        print("\n\n" + "=" * 70)
        print("📊 EVALUATION SUMMARY")
        print("=" * 70)
        
        total = len(self.results)
        correct = sum(1 for r in self.results if r["correct"])
        accuracy = (correct / total * 100) if total > 0 else 0
        
        # Overall stats
        print(f"\n✅ Correct: {correct}/{total} ({accuracy:.1f}%)")
        print(f"❌ Incorrect: {total - correct}/{total}")
        
        # Break down by type
        in_doc_results = [r for r in self.results if r["type"] == "in_doc"]
        out_doc_results = [r for r in self.results if r["type"] == "out_of_doc"]
        
        in_doc_correct = sum(1 for r in in_doc_results if r["correct"])
        out_doc_correct = sum(1 for r in out_doc_results if r["correct"])
        
        print(f"\n📗 In-Doc Questions: {in_doc_correct}/{len(in_doc_results)} correct")
        print(f"📕 Out-of-Doc Questions: {out_doc_correct}/{len(out_doc_results)} correct")
        
        # Confidence distribution
        print(f"\n📊 Confidence Distribution:")
        green_count = sum(1 for r in self.results if r["tier"] == "green")
        amber_count = sum(1 for r in self.results if r["tier"] == "amber")
        red_count = sum(1 for r in self.results if r["tier"] == "red")
        
        print(f"   🟢 Green (>0.80): {green_count}")
        print(f"   🟡 Amber (0.50-0.79): {amber_count}")
        print(f"   🔴 Red (<0.50): {red_count}")
        
        # Success criteria
        print(f"\n🎯 Success Criteria:")
        print(f"   Target: ≥90% accuracy")
        print(f"   Actual: {accuracy:.1f}%")
        
        if accuracy >= 90:
            print(f"   ✅ SUCCESS!")
        else:
            print(f"   ⚠️  Below target")
        
        # Failures
        failures = [r for r in self.results if not r["correct"]]
        if failures:
            print(f"\n❌ Failed Questions:")
            for f in failures:
                print(f"   - {f['question'][:60]}...")
                print(f"     Expected: {f['expected']}, Got: {f['actual']} (conf: {f['confidence']:.3f})")
        
        print("\n" + "=" * 70)


def main():
    """Run evaluation."""
    # Check if vector store exists
    import config
    if not os.path.exists(config.VECTOR_DB_DIR):
        print("❌ Vector store not found!")
        print("   Please run ingestion first: python src/ingest.py")
        return
    
    evaluator = Evaluator()
    evaluator.run_evaluation()


if __name__ == "__main__":
    main()
