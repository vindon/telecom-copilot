# Telecom AI Copilot — Quickstart

## 1. One-command local environment

```bash
cp .env.example .env          # Add your OPENAI_API_KEY at minimum
make docker-up
```

- Frontend → http://localhost:3000
- Backend API + docs → http://localhost:8000/docs
- Chroma UI (vector) → http://localhost:8001

## 2. Manual (fast dev)

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m app.rag.ingestion          # Seed the vector store (Chroma)
uvicorn app.main:app --reload

# Frontend (new terminal)
cd frontend
npm install
npm run dev
```

## 3. Talk to it

1. Go to http://localhost:3000/onboarding
2. Pick persona, lines, budget, needs → Continue
3. Chat naturally. The full 17-agent graph runs on every message.
4. Rich recommendation cards, comparisons, and next actions appear automatically.

## 4. Evaluation

```bash
make eval
# or
cd backend && python -m app.evaluation.run_ragas
```

## 5. Tests

```bash
make test
# or
cd backend && PYTHONPATH=. pytest -q
cd frontend && npm test
```

## Common issues

- Missing OPENAI_API_KEY → set in .env (backend will still partially work with fallback logic in some nodes).
- Vector store empty → run the ingestion script.
- Port conflicts → change in docker-compose or .env.

This is a complete, production-pattern reference implementation.
}
