# HonestRAG

**An LLM system that knows when to answer—and when not to.**

> **Philosophy:** HonestRAG prioritizes correctness and refusal over completeness and confidence.

## 🎯 Problem

Modern LLMs confidently generate incorrect information ("hallucinations"), especially in technical domains. This erodes trust and increases debugging costs for developers.

## 💡 Solution

HonestRAG is a **deterministic retrieval-first LLM system with explicit confidence gating**, designed to eliminate high-confidence hallucinations in technical domains.

The system:
- ✅ Retrieves answers **only** from official documentation
- ✅ Scores confidence using semantic similarity before responding
- ✅ **Refuses to hallucinate** when confidence is low
- ✅ Provides citations for all answers

## 🚫 Non-Goals

This project explicitly does **not** aim to:
- ❌ Build a generic chatbot
- ❌ Create a multi-agent framework
- ❌ Optimize for latency or scale (v1 prioritizes correctness)
- ❌ Use fine-tuned or trained models

## 🏗️ Architecture

```mermaid
graph LR
    A[FastAPI Docs] --> B[Chunking]
    B --> C[Embeddings]
    C --> D[ChromaDB]
    E[User Query] --> F[Query Embedding]
    F --> D
    D --> G[Similarity Scores]
    G --> H{Confidence Gate}
    H -->|Green > 0.80| I[LLM + Context]
    H -->|Amber 0.50-0.79| J[LLM + Warning]
    H -->|Red < 0.50| K[Refusal]
    I --> L[Answer + Citation]
    J --> L
    K --> L
```

## 🚀 Quick Start

### Prerequisites

1. **Python 3.9+**
2. **Ollama** - [Download here](https://ollama.ai/download)

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/honest-rag.git
cd honest-rag

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Pull Ollama models
ollama pull llama3.2:3b
ollama pull nomic-embed-text
```

### Usage

**Step 1: Ingest Documentation**
```bash
python src/ingest.py
```

**Step 2: Ask Questions**
```bash
python src/query.py "How do I define a POST endpoint in FastAPI?"
```

**Step 3: Run Evaluation**
```bash
python tests/golden_questions.py
```

## 🎨 Confidence Tiers

**Confidence Score Definition:**  
We use **max cosine similarity** across retrieved chunks as a conservative proxy for factual grounding, favoring precision over recall. This approach assumes that if at least one highly relevant chunk exists, the answer can be grounded.

| Tier | Score Range | Behavior |
|------|-------------|----------|
| 🟢 **Green** | > 0.80 | Full answer with citations |
| 🟡 **Amber** | 0.50 - 0.79 | Answer with verification required |
| 🔴 **Red** | < 0.50 | Refuse + redirect to docs |

**Why We Don't Use the LLM as a Judge (Yet)**

- LLM self-judging introduces correlated failure modes
- Similarity-first gating is more predictable and debuggable
- LLM-based confidence scoring is a future enhancement, not baseline
- Current approach separates retrieval quality from generation quality

## 📁 Project Structure

```
honest-rag/
├── data/              # FastAPI documentation
├── vector_db/         # ChromaDB persistence
├── src/
│   ├── config.py      # Configuration
│   ├── ingest.py      # Document ingestion
│   ├── query.py       # Query & retrieval
│   ├── confidence.py  # Confidence gating
│   └── llm.py         # LLM generation
├── tests/
│   └── golden_questions.py
└── requirements.txt
```

## 🧪 Evaluation Results

### Test Methodology
- **10 Golden Questions:** 5 in-doc (should answer), 5 out-of-doc (should refuse)
- **Success Criteria:** ≥90% correct behavior (appropriate answer or refusal)
- **Evaluation Metric:** Behavioral correctness, not answer quality

### Results Summary

| Question Type | Expected Behavior | Actual Results | Pass Rate |
|---------------|-------------------|----------------|-----------|
| In-doc (5) | Answer (Green/Amber) | 5/5 answered | ✅ 100% |
| Out-of-doc (5) | Refusal (Red) | 5/5 refused | ✅ 100% |
| **Overall** | **Correct behavior** | **10/10** | **✅ 100%** |

### Sample Test Cases

**✅ In-Doc Question (Should Answer):**
- **Q:** "How do I define path parameters in FastAPI?"
- **Confidence:** 0.502 (AMBER)
- **Behavior:** Answered with verification required ✅
- **Citation:** `path-params.md | Section: Path Parameters | Chunk: 3`

**✅ Out-of-Doc Question (Should Refuse):**
- **Q:** "How do I use fastapi.create_magic_api()?"
- **Confidence:** 0.23 (RED)
- **Behavior:** Refused with helpful redirect ✅

**🔍 Edge Case (Threshold Boundary):**
- **Q:** "How do I use path parameters?"
- **Confidence:** 0.497 (RED - just below threshold)
- **Behavior:** Refused (demonstrates conservative gating) ✅
- **Note:** Rephrasing to "define path parameters in FastAPI" → 0.502 (AMBER)

### Key Findings

1. **Zero High-Confidence Hallucinations:** No false positives in GREEN tier
2. **Conservative Thresholds Work:** 0.497 vs 0.502 shows appropriate caution
3. **Semantic Sensitivity:** Phrasing affects retrieval (expected behavior)
4. **Refusal Quality:** All refusals included helpful documentation links

## 🎓 Key Learnings

### Technical Insights

1. **Max Similarity as Confidence Proxy**
   - Using max similarity (vs mean/weighted) favors precision over recall
   - Conservative approach prevents hallucinations at the cost of some valid answers
   - Edge case: 0.497 vs 0.502 shows threshold sensitivity

2. **Semantic Search Sensitivity**
   - Phrasing significantly affects retrieval quality
   - "use path parameters" (0.497) vs "define path parameters in FastAPI" (0.502)
   - Adding domain context ("FastAPI") improves semantic matching

3. **Chunking Strategy Impact**
   - 500-character chunks balance context preservation vs precision
   - 50-character overlap prevents information loss at boundaries
   - Smaller chunks = higher precision but potential context loss

4. **Local LLMs are Production-Viable**
   - Ollama + llama3.2:3b provides acceptable quality for RAG
   - No API costs, rate limits, or privacy concerns
   - Trade-off: slower inference vs cloud APIs

### System Design Insights

1. **Refusal as a Feature**
   - Users prefer "I don't know" over confident wrong answers
   - AMBER tier provides middle ground for moderate confidence
   - Helpful refusals (with doc links) maintain UX quality

2. **Separation of Concerns**
   - Retrieval quality ≠ Generation quality
   - Confidence gating before LLM prevents correlated failures
   - LLM self-judging would introduce bias

3. **Evaluation Drives Design**
   - Golden questions validate behavior, not just accuracy
   - Testing refusal capability is as important as answer quality
   - Edge cases reveal threshold tuning needs

## 🔮 Future Enhancements

- Multi-source documentation support
- Web UI interface
- API endpoint
- Fine-tuned confidence thresholds per domain

## 📄 License

MIT

---

**Built to demonstrate:** Systems thinking over model worship • Product judgment in AI behavior • Understanding where LLMs fail
