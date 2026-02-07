# HonestRAG

**An LLM system that knows when to answer—and when not to.**

## 🎯 Problem

Modern LLMs confidently generate incorrect information ("hallucinations"), especially in technical domains. This erodes trust and increases debugging costs for developers.

## 💡 Solution

HonestRAG is a documentation-grounded AI assistant that:
- ✅ Retrieves answers **only** from official documentation
- ✅ Scores confidence before responding
- ✅ **Refuses to hallucinate** when confidence is low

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

| Tier | Score Range | Behavior |
|------|-------------|----------|
| 🟢 **Green** | > 0.80 | Full answer with citations |
| 🟡 **Amber** | 0.50 - 0.79 | Answer + disclaimer |
| 🔴 **Red** | < 0.50 | Refuse + redirect to docs |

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

*(Will be populated after testing)*

## 🎓 Key Learnings

*(Will be documented after completion)*

## 🔮 Future Enhancements

- Multi-source documentation support
- Web UI interface
- API endpoint
- Fine-tuned confidence thresholds per domain

## 📄 License

MIT

---

**Built to demonstrate:** Systems thinking over model worship • Product judgment in AI behavior • Understanding where LLMs fail
