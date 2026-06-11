# Deployment Guide — Telecom AI Copilot

**Version**: 1.0 | **Last Updated**: 2026-06-11

This document covers local (no-Docker), containerized, and production deployment of the full multi-agent system, including how the Claude Code automations fit into the lifecycle.

---

## 1. Local Development (Recommended — No Docker)

Use the `dev-env-setup` skill (see `.claude/skills/dev-env-setup/SKILL.md`).

### One-time setup (via skill)
```bash
cp .env.example .env   # Add your OPENAI_API_KEY at minimum (placeholder works with fallbacks)
```

Run the skill (in Claude Code / Cursor / etc.):
```bash
claude --skill dev-env-setup
```

This handles:
- Python 3.12 venv + requirements (with PYO3 compat flag if needed).
- Postgres@16 + Redis via brew services + DB/user creation (idempotent).
- `npm install --legacy-peer-deps` in frontend (React 19 RC + Next 15 reality).
- .env and port validation.
- Exact launch commands and verification steps.

### Manual (if not using the skill)
See the embedded script inside `.claude/skills/dev-env-setup/SKILL.md` or the Quickstart in the main README.

**Verify the stack**:
- Backend: `curl http://localhost:8000/health` → `{"status":"healthy", ...}`
- Postgres: `PGPASSWORD=telecom_secure_password_change_in_prod psql -h localhost -U telecom -d telecom_copilot -c "SELECT current_user, current_database();"`
- Redis: `redis-cli ping` → PONG
- Frontend: http://localhost:3000 loads without 500 (onboarding and chat pages).

**Launch commands** (what the skill prints):
```bash
# Terminal 1
source backend/.venv/bin/activate
cd backend
uvicorn app.main:app --reload

# Terminal 2
cd frontend
npm run dev
```

Product URLs:
- UI: http://localhost:3000 (start with /onboarding or go straight to /chat)
- API docs: http://localhost:8000/docs

---

## 2. Containerized Local (Optional Parity)

```bash
docker compose up --build
```

This brings up the original services (Postgres, Redis, Chroma) + backend + frontend exactly as defined in `docker-compose.yml`.

Useful when you want container parity with the production images without standing up k8s.

**Note**: The primary supported local experience is the no-Docker path via the `dev-env-setup` skill (faster, matches the original "grok build nightmares" complaint we solved).

---

## 3. Production Reference (AWS + Kubernetes)

### 3.1 Infrastructure Provisioning (Terraform)
Path: `terraform/`

Modules:
- `vpc` — Networking foundation
- `eks` — Kubernetes cluster
- `rds` — Managed Postgres (long-term memory, rec history, feedback)
- `redis` — ElastiCache (short-term convos + per-session research cache)
- Root `main.tf` / `variables.tf` — ECR repos for images + wiring

After `terraform apply` you will have:
- EKS cluster endpoint
- RDS instance
- ElastiCache cluster
- ECR repositories (`telecom-copilot-backend`, `telecom-copilot-frontend`)

### 3.2 Kubernetes Deployment
Path: `k8s/`

- `base/deployment.yaml`, `service.yaml`, `configmap.yaml`
- `overlays/dev/` and `overlays/prod/` (Kustomize)

**Required secrets** (inject via your platform — never in the repo or images):
- `OPENAI_API_KEY` (or Anthropic)
- `DATABASE_URL` (pointing at your RDS instance)
- `REDIS_URL` (pointing at ElastiCache)
- `PINECONE_API_KEY` (if using Pinecone in prod instead of self-managed vector)
- `LANGCHAIN_API_KEY` (for tracing)

**Image promotion**:
- CI builds and pushes to ECR with immutable tags (git SHA).
- Update the overlay (or let your GitOps controller do it) and apply.

**Example apply (after images are in ECR)**:
```bash
kubectl apply -k k8s/overlays/prod
```

### 3.3 CI/CD (GitHub Actions)
- `.github/workflows/ci.yml` — lint, test (pytest + vitest), build containers, basic security placeholder.
- `.github/workflows/deploy-aws.yml` — on main: build & push, then example deployment step (kubectl set image or ArgoCD/Flux sync).

**Recommended production hardening**:
- Wire `agent-qa` skill (or equivalent RAGAS + graph integrity + citation checks) into CI and fail the build on critical regressions.
- Use OIDC for AWS (no long-lived keys).
- Require subagent review (via PR comments or separate job) on changes to `backend/app/agents/`, research tools, or prompts.

### 3.4 Observability in Production
- **LangSmith**: Set `LANGCHAIN_TRACING_V2=true` + key. Every agent step, tool call (including research), and final recommendation is traceable.
- Platform logs/metrics (CloudWatch, Prometheus, Datadog, etc.).
- Alert on: high fallback rate (should be near zero), low confidence volume, RAGAS score drops, error rate on /chat, research freshness (time since last successful live fetch for major carriers).

---

## 4. Database, Cache & Vector Store in Production

- **Postgres (RDS)**: Long-term memory and feedback. The app calls `postgres_memory.init_db()` on startup (or run migrations separately). Use read replicas for analytics/eval workloads if needed.
- **Redis (ElastiCache)**: Short-term conversation history + per-session research cache + rate limiting. Enable cluster mode for scale.
- **Vector Store**: Pinecone is the recommended production path (the code already supports it via the vector store abstraction). Use metadata filtering aggressively (carrier, effective_date, eligibility_tags) so queries stay fast and cheap.

**Backup / DR**:
- RDS automated snapshots + cross-region copies.
- ElastiCache backups.
- Vector index snapshots (Pinecone) or treat the curated seed (`data/seed/`) as the ultimate source of truth and re-ingest if the vector store is lost.

---

## 5. Secrets & Configuration

- `.env.example` is the contract.
- Never commit real keys.
- In Kubernetes: Use Secrets (or External Secrets Operator, Sealed Secrets, etc.).
- Rotate LLM / DB / vector keys regularly. The resilient fallback path in the chat router means a temporary key outage does not produce useless responses for users.

---

## 6. Scaling, Performance & Cost

- **Backend**: Horizontal scaling via more replicas (stateless workers).
- **Research**: Per-session cache dramatically reduces external calls. The hybrid curated + live model means you only pay for live research when it adds value.
- **LLM**: The deterministic fallback + Critic (which can surface weak drafts) + per-session caching keep token usage under control. Monitor per-recommendation cost in LangSmith.
- **Database**: Connection pooling + read replicas as load grows.
- **Vector**: Metadata filtering + sharding by carrier/effective_date keeps queries cheap.

---

## 7. Security & Compliance in Production

- Non-root containers (Dockerfiles already enforce this).
- Network policies / security groups: Backend only talks to RDS, ElastiCache, vector store, and LLM providers. Frontend only talks to backend.
- WAF + rate limiting in front of the public endpoint.
- PII: Safety Guard node + masking before any LLM or log. The system is designed to only ever need public carrier data.
- Audit: Every recommendation carries `trace_id` + citations. Feedback is stored with linkage to what was shown. This satisfies most compliance regimes for recommendation systems in regulated verticals.

---

## 8. Disaster Recovery & Rollback

- **Application**: Deploy a previous known-good image tag.
- **Database**: Restore from RDS snapshot (test this regularly).
- **Vector**: Re-ingest from the curated seed (the ultimate source of truth) or restore from Pinecone snapshot.
- **Secrets**: Have a documented break-glass rotation process.

---

## 9. Common Gotchas & Mitigations

- **Carrier pages change or research becomes stale**: Hybrid model + per-session cache + strong disclaimers + Critic checks + `agent-qa` skill are the mitigations. Consider adding a simple freshness monitor.
- **LLM key issues or rate limits**: The chat router fallback (get_plans + calculate_simple_tco + research) is the mitigation. Test this path in your staging environment.
- **Graph / state regressions** (the old "intent" node vs state key class of bug): `langgraph-agent-reviewer` subagent + `agent-qa` skill + hooks catch these before they reach users.
- **Frontend React 19 RC fragility**: The `--legacy-peer-deps` + explicit `next-themes` + the type fixes in ChatInterface.tsx are the current mitigations. Pin and test builds on every change.
- **"It works in Docker but not locally" (or vice versa)**: The `dev-env-setup` skill is the source of truth for the no-Docker path. Keep the Docker and no-Docker paths as close as practical.

---

## 10. GitOps / Team Workflow Recommendations

- Keep k8s overlays and Terraform in the same repo as the application (already the case).
- Use image digests or immutable tags in production overlays.
- Let your GitOps controller (ArgoCD, Flux, etc.) handle the actual apply after CI + quality gates (`agent-qa` + subagent reviews) have passed.
- Separate "plan" and "apply" permissions for Terraform.

---

## 11. Related Documents

- `docs/ARCHITECTURE.md` — High-level diagrams and principles.
- `docs/AGENT_WORKFLOWS.md` — Detailed node execution (including Critic).
- `docs/CLAUDE_AUTOMATIONS.md` — How the .claude/ automations are used in development and can be mirrored in CI.
- `docs/PRD.md` — The product requirements that deployment must support.
- `docs/CONTRIBUTING.md` — How contributors should work with the automations and quality bar.
- `terraform/`, `k8s/`, `.github/workflows/` — The actual implementation artifacts.
- `.claude/skills/dev-env-setup/SKILL.md` — The canonical local setup reference.

---

This deployment model, combined with the resilient factual multi-agent core and the baked-in Claude automations, is what allows the Telecom AI Copilot to be operated at a quality and velocity level that exceeds what most enterprise recommendation systems achieve. Quality and reliability are designed in, not hoped for.