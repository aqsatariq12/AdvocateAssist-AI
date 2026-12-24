# Advocate Assistant
AI-powered legal information and advocate referral platform for Pakistan.

**Stack:** FastAPI, PostgreSQL + pgvector, Agno, Gemini, Ollama (nomic-embed-text), Streamlit, Alembic

## Run
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and fill it in
3. `uvicorn backend.main:app --reload`
4. `streamlit run frontend/app.py`

Requires an existing database with the project tables and legal knowledge base.