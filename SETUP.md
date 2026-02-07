# HonestRAG - Setup & Usage Guide

## 🚀 Quick Setup Instructions

### Step 1: Install Ollama

**Windows:**
1. Download from https://ollama.ai/download
2. Run the installer
3. Ollama will start automatically

**Verify installation:**
```powershell
ollama --version
```

### Step 2: Pull Required Models

```powershell
# Pull the LLM model (3GB download)
ollama pull llama3.2:3b

# Pull the embedding model (274MB download)
ollama pull nomic-embed-text
```

### Step 3: Set Up Python Environment

```powershell
# Navigate to project directory
cd c:\Users\Sidda\OneDrive\Desktop\Personal_Pro\HonestRAG

# Activate virtual environment
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Step 4: Run Ingestion Pipeline

```powershell
python src\ingest.py
```

This will:
- Download FastAPI documentation
- Chunk the documents
- Generate embeddings
- Create vector database

**Expected output:**
```
📥 Downloading FastAPI documentation...
  ✓ Downloaded first-steps.md (2341 chars)
  ✓ Downloaded path-params.md (3127 chars)
  ...
✅ Ingestion Complete!
```

### Step 5: Ask Questions!

**Interactive mode:**
```powershell
python src\main.py
```

**Single question:**
```powershell
python src\main.py "How do I create a GET endpoint?"
```

### Step 6: Run Evaluation

```powershell
python tests\golden_questions.py
```

## 🎯 Expected Behavior Examples

### 🟢 Green Tier (High Confidence)
**Question:** "How do I define a GET endpoint in FastAPI?"

**Response:**
```
🟢 High Confidence (confidence: 0.92)

To define a GET endpoint in FastAPI, use the @app.get() decorator...

---
*Answer generated from FastAPI documentation*
```

### 🟡 Amber Tier (Moderate Confidence)
**Question:** "What are some advanced query parameter features?"

**Response:**
```
🟡 Moderate Confidence (confidence: 0.65)

⚠️ Moderate Confidence (0.65) - This answer is based on available 
documentation, but may not be complete. Please verify against the 
official FastAPI docs.

Based on the documentation, query parameters can include...

---
*Answer generated from FastAPI documentation*
```

### 🔴 Red Tier (Low Confidence - Refusal)
**Question:** "How do I use fastapi.create_magic_api()?"

**Response:**
```
🔴 Low Confidence - Cannot Answer Reliably

I don't have sufficient information in the FastAPI documentation to 
answer this question confidently.

Your question: How do I use fastapi.create_magic_api()?

What to do:
1. Check the official FastAPI documentation: https://fastapi.tiangolo.com/
2. Try rephrasing your question to match documented features
3. Verify the feature/API you're asking about exists in FastAPI

Note: I only answer questions that are clearly documented to avoid hallucinations.
```

## 🔧 Troubleshooting

### "Ollama connection refused"
```powershell
# Start Ollama service
ollama serve
```

### "Vector store not found"
Run ingestion first:
```powershell
python src\ingest.py
```

### "Module not found"
Activate virtual environment:
```powershell
.\venv\Scripts\activate
pip install -r requirements.txt
```

## 📊 Next Steps

1. ✅ Complete setup
2. ✅ Run ingestion
3. ✅ Test with sample questions
4. ✅ Run evaluation suite
5. 📝 Document learnings in README
