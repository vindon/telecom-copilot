.PHONY: help dev-backend dev-frontend dev ingest eval test lint format docker-up docker-down k8s-apply clean

help:
	@echo "Telecom AI Copilot - Fortune 100 Grade Platform"
	@echo ""
	@echo "  make dev-backend     - Run FastAPI backend (uvicorn) with reload"
	@echo "  make dev-frontend    - Run Next.js dev server"
	@echo "  make dev             - Run both backend + frontend (tmux recommended)"
	@echo "  make ingest          - Ingest seed data into vector store (Chroma local by default)"
	@echo "  make eval            - Run RAGAS + custom evaluation suite"
	@echo "  make test            - Run all backend + frontend tests"
	@echo "  make lint            - Ruff + mypy + eslint + tsc"
	@echo "  make format          - Black + isort + prettier"
	@echo "  make docker-up       - docker compose up --build"
	@echo "  make docker-down     - docker compose down -v"
	@echo "  make k8s-apply       - Apply k8s manifests (dev overlay)"
	@echo "  make clean           - Remove caches, generated chunks, .next"

# -----------------------------------------------------------------------------
# Development
# -----------------------------------------------------------------------------
dev-backend:
	cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

dev-frontend:
	cd frontend && npm run dev

dev:
	@echo "Use tmux or two terminals:"
	@echo "  Terminal 1: make dev-backend"
	@echo "  Terminal 2: make dev-frontend"

# -----------------------------------------------------------------------------
# Data & Evaluation
# -----------------------------------------------------------------------------
ingest:
	cd backend && python -m app.rag.ingestion

eval:
	cd backend && python -m app.evaluation.run_ragas

# -----------------------------------------------------------------------------
# Quality
# -----------------------------------------------------------------------------
test:
	cd backend && pytest -q --tb=short
	cd frontend && npm test -- --watchAll=false || true

lint:
	cd backend && ruff check app tests && mypy app --ignore-missing-imports || true
	cd frontend && npx eslint . --ext .ts,.tsx || true
	cd frontend && npx tsc --noEmit || true

format:
	cd backend && black app tests && isort app tests
	cd frontend && npx prettier --write .

# -----------------------------------------------------------------------------
# Docker
# -----------------------------------------------------------------------------
docker-up:
	docker compose up --build

docker-down:
	docker compose down -v --remove-orphans

# -----------------------------------------------------------------------------
# Kubernetes (assumes kubectl + current context set)
# -----------------------------------------------------------------------------
k8s-apply:
	kubectl apply -k k8s/overlays/dev

# -----------------------------------------------------------------------------
# Cleanup
# -----------------------------------------------------------------------------
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name ".next" -exec rm -rf {} +
	rm -rf data/chunks/* backend/.chroma frontend/.next
	@echo "Clean complete."