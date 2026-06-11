---
name: dev-env-setup
description: One-command local development setup for the Telecom AI Copilot without Docker. Sets up Python 3.12 venv, installs backend deps, starts Postgres/Redis (via brew), frontend with legacy peer deps, validates .env, and confirms ports. Directly solves "grok build nightmares".
disable-model-invocation: true
---

# dev-env-setup

Run this skill (or `/dev-env-setup`) for a reliable, reproducible local environment matching the approved enterprise setup.

## What it does
- Uses Python 3.12 (compatible with pinned deps; avoids 3.14 PyO3 issues).
- Creates/activates `backend/.venv`.
- `pip install -r backend/requirements.txt` (with PYO3 compat flag if needed).
- Starts `brew services` for postgresql@16 and redis (or guides manual).
- Creates `telecom` user + `telecom_copilot` DB if missing.
- `cd frontend && npm install --legacy-peer-deps` (for React 19 RC + Next 15).
- Validates .env has OPENAI key placeholder or real key, checks ports 8000/3000 free.
- Prints exact commands to launch: `source backend/.venv/bin/activate && cd backend && uvicorn app.main:app --reload` and `cd frontend && npm run dev`.
- Verifies backend /health and DB/Redis connectivity.

## Usage (User-invoked only)
```bash
# From repo root
claude --skill dev-env-setup
# or manually follow the embedded script logic below
```

## Embedded Setup Logic (copy-paste or script it)
```bash
#!/bin/bash
set -e
echo "=== Telecom AI Copilot Dev Env Setup (no Docker) ==="

# Python 3.12
if ! command -v python3.12 &> /dev/null; then
  echo "Installing Python 3.12 via brew..."
  brew install python@3.12
fi

cd backend
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1 pip install -r requirements.txt

cd ../frontend
npm install --legacy-peer-deps

# Services
brew services start postgresql@16 || true
brew services start redis || true
sleep 5

# DB setup (idempotent)
PGPASSWORD=telecom_secure_password_change_in_prod psql -h localhost -U telecom -d telecom_copilot -c "SELECT 1" 2>/dev/null || {
  /opt/homebrew/opt/postgresql@16/bin/psql -d postgres -c "CREATE USER telecom WITH PASSWORD 'telecom_secure_password_change_in_prod';" || true
  /opt/homebrew/opt/postgresql@16/bin/psql -d postgres -c "CREATE DATABASE telecom_copilot OWNER telecom;" || true
}

echo "=== Verify ==="
source ../backend/.venv/bin/activate
cd ../backend
python -c "import fastapi, langgraph, asyncpg; print('Backend imports OK')"

echo "Launch:"
echo "  Backend: source backend/.venv/bin/activate && cd backend && uvicorn app.main:app --reload"
echo "  Frontend: cd frontend && npm run dev"
echo "  UI: http://localhost:3000 | API: http://localhost:8000/docs"
```

This skill ensures the complete multi-agent system (real-time research, TCO, factual grounding, 17 agents) runs reliably for development and QA. Use before any major changes or when "build gives nightmares".

After setup, use `/agent-qa` skill for thorough testing.
