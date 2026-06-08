# PlacementIntel

PlacementIntel is a prototype search assistant for campus placement experiences. It ingests placement reports (PDFs), builds a FAISS vector index with sentence-transformers embeddings, and answers company- and topic-specific queries by retrieving relevant excerpts and (optionally) synthesizing answers with an LLM.

## Features
- PDF ingestion and semantic chunking of placement experience documents
- Vector search using `all-MiniLM-L6-v2` embeddings and FAISS
- Company- and topic-specific query filtering
- Optional answer generation via Google Gemini (requires API key)

## Quick start (python service)

1. Create and activate a virtual environment (Windows):

```powershell
cd python-service
python -m venv .venv
.\.venv\Scripts\activate
```

2. Install Python dependencies:

```powershell
pip install -r requirements.txt
```

3. Create `.env` from the example and add your API key:

```text
copy python-service\.env.example python-service\.env
# then edit python-service\.env and set GEMINI_API_KEY
```

4. Run the service:

```powershell
cd python-service
uvicorn src.main:app --reload --port 8000
```

Notes:
- The LLM generation step depends on an external Gemini API key and may be rate-limited.
- Do not commit your `.env` file — `python-service/.gitignore` ignores it.
