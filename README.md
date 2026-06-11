# Telecom AI Copilot

**Enterprise-Grade, Self-Improving Multi-Agent AI Platform for US Telecom Decisions**

> **Not a support bot.**  
> A production-ready strategic decision-support system that helps US consumers make confident, data-driven choices about mobile plans, devices, trade-ins, and carriers — like NerdWallet + Kayak + an expert digital advisor, built to enterprise standards and beyond.

**Live Product (after local setup):**  
- Frontend UI: http://localhost:3000  
- Backend API + Swagger: http://localhost:8000/docs  

---

## Executive Summary

Telecom AI Copilot is a **Fortune-100 grade, multi-agent recommendation system** designed for the complex US wireless market (Verizon, T-Mobile, AT&T + Visible). It combines:

- **Real-time factual research** (hybrid curated seed + live public web fetches via free tools like DuckDuckGo + page parsing; per-session caching; strict "only verified facts" rules — no assumptions, no ambiguity).
- **Transparent Total Cost of Ownership (TCO)** modeling (plan + device credits + rough taxes; effective monthly after credits always shown).
- **17+ specialized LangGraph agents** with reflection/critique, safety, confidence scoring, human escalation, and evaluation.
- **Proactive, direct UX**: First-pass answers from your initial query. Ranked options with tradeoffs, citations (source + date + links), and strong disclaimers. Minimal leading questions.
- **Baked-in Claude Code automations** (hooks, skills, subagents, MCP recommendations) for self-auditing, zero-friction dev, and continuous quality — turning "grok build nightmares" into reliable, high-velocity iteration.
- **Rigorous grounding & eval**: RAGAS + golden dataset, citation enforcement, "never fabricate", only visible/active plans, factual-only research.

**Why it beats typical enterprise copilots**:
- **Grounding & Trust**: Always cites verified public sources + dates + links. Real-time research (not stale data). No hallucinations or "see the app".
- **Decision Quality**: Full TCO (not just sticker price), multi-factor personalization (personas, eligibility, usage, travel), explicit tradeoffs, compliance notes.
- **Reliability**: Resilient fallbacks ensure **real results every time** (never generic "trouble reaching" errors). Critic node for self-reflection on factuality/directness/citations.
- **Agentic Excellence** (Claude SDK standards): Structured state, tool calling, reflection loops, human-in-the-loop, observability (LangSmith), adversarial testing, self-QA via automations.
- **DevEx & Maintainability**: Full .claude/ automations (auto-lint/test on edit, dev-env-setup skill, agent-qa skill, specialized reviewers). No-Docker local run. Production k8s/Terraform/CI.
- **Measurable**: Built-in RAGAS eval, golden dataset (50+ cases across personas/journeys), citation/factual checks, expandable to 500+.

It is **not** a generic chatbot. It is a regulated, high-stakes recommendation engine with enterprise controls (safety, auditability, explainability) and consumer-friendly directness.

**Sample Data Notice**: Seed data (`data/seed/`) is realistic but labeled **SAMPLE — FOR DEMONSTRATION**. The system prioritizes live public sources via research tools. Always verify final offers on carrier sites.

---

## Table of Contents
- [Product Vision & Philosophy](#product-vision--philosophy)
- [Target Personas & Journeys](#target-personas--journeys)
- [Key Features (Enterprise-Beating)](#key-features-enterprise-beating)
- [Quickstart (No Docker — Recommended)](#quickstart-no-docker--recommended)
- [Architecture](#architecture)
- [Multi-Agent System (17+ Agents + Critic)](#multi-agent-system-17-agents--critic)
- [Real-Time Research & Grounding (USP)](#real-time-research--grounding-usp)
- [Claude Code Automations (Self-Improving DevEx)](#claude-code-automations-self-improving-devex)
- [Evaluation & Quality Bar](#evaluation--quality-bar)
- [Development & Testing](#development--testing)
- [Deployment](#deployment)
- [Security, Compliance & Safety](#security-compliance--safety)
- [Roadmap & Best Course of Action](#roadmap--best-course-of-action)
- [Contributing](#contributing)
- [License & Acknowledgments](#license--acknowledgments)

---

## Product Vision & Philosophy

US telecom plans are deliberately complex: different marketing, frequent promos, opaque trade-in math, eligibility programs, taxes/fees, device financing, rural vs urban coverage, and international needs.

**Vision**: Reduce decision fatigue with **objective, source-grounded, total-cost-aware recommendations** that feel like a world-class (non-salesy) expert advisor.

**Core Philosophy** (strictly enforced):
- Never say "X is best." Always: "For [your exact situation], here are the verified options with effective monthly costs, tradeoffs, and sources."
- **Only verified facts** from public carrier pages or curated seed (with `last_verified`, `source_url`, `active`/`visible` flags).
- **Direct first-pass answers** from your initial message. No leading questions unless you ask.
- **Always show effective monthly after credits** (plan + device trade-in math).
- **Citations mandatory**: source + date + clickable link. Strong "Verify on carrier site" disclaimers.
- If uncertain → say so or show nearest verified info. Never fabricate or be ambiguous.
- Visible/public plans prioritized. Non-active plans excluded.

This is the bar for regulated recommendation systems.

---

## Target Personas & Journeys

### Personas
- **Families** (multi-line optimization, shared data, parental controls)
- **Gen Z** (unlimited + streaming, latest phones)
- **Millennials** (value, flexibility, no long contracts)
- **Seniors (55+)** (simplicity, affordability, large print, reliable coverage)
- **Hispanic Customers** (bilingual-ready architecture)
- **Students** (budget plans, device deals)
- **Military & First Responders** (eligibility programs, stacking)
- **Frequent Travelers** (international roaming, eSIM)
- **Heavy Streamers / Gamers** (high data, hotspot priority, low latency)
- **Budget-Conscious** (cost optimization, BYOD, prepaid vs postpaid)

### Core User Journeys (Proactive Support)
1. **New Customer**: Carrier selection → Plan rec (with TCO) → Device + trade-in → Checkout guidance.
2. **Family**: # of lines + usage profiles → Shared plan optimization (TCO across lines).
3. **Upgrade / Trade-in**: Current device(s) → Live trade-in value research → New device + plan fit with effective costs.
4. **Senior / Simple**: Age qualification → Simplified affordable plans → Coverage reality check.
5. **International / Traveler**: Travel patterns → Roaming benefits comparison → Best carrier fit.
6. **Budget / Eligibility**: Persona signals (military, student, 55+) → Stacked discounts + visible plans.

The system detects signals from your first message and delivers a rich first-pass answer.

---

## Key Features (Enterprise-Beating)

### Real-Time Research & Grounding (Core USP)
- Hybrid: Curated high-quality seed (visible/active plans, devices, promos, trade-ins, coverage, FAQs with `last_verified`, `source_url`, `credit_schedule_months`) + live public fetches (DuckDuckGo discovery + direct carrier pages).
- Strict factual extraction (LLM only for structuring fetched text; "only verified facts"; empty or "nearest info" if uncertain).
- Per-session caching for freshness without hammering sites.
- Always: `source_url` + `as_of` + link in responses and UI.

### Transparent TCO & Optimization
- Simple but practical Total Cost of Ownership: Plan after autopay/discounts + device monthly after trade-in credits spread + rough taxes.
- Effective monthly after credits always surfaced for device-involved recs.
- 12/24/36-month views, credit mechanics explained.
- Multi-line, eligibility stacking, promo awareness.

### Multi-Agent System (LangGraph + Reflection)
- 17+ specialized agents (see detailed section below) + **Critic** node for self-reflection on factuality, directness, citations, TCO.
- Deterministic routing with strong state hygiene (no node/state key conflicts).
- Tool calling (get_plans, research_*, calculate_simple_tco, etc.) with structured outputs.
- Safety (PII masking, injection defense), Confidence scoring + Human Escalation, Evaluation (RAGAS).
- Proactive first-pass + direct responses. No fluff.

### Proactive, Direct, High-Trust UX (Next.js 15)
- Onboarding for quick persona/usage capture.
- Streaming chat that surfaces rich recommendation cards immediately.
- Cards show: rank, carrier/plan, effective monthly, key benefits, tradeoffs, next actions, sources (as hyperlinks), "as of" date, live research flag.
- Comparison tables with TCO dimensions.
- Always-on disclaimers with links. Responsive, dark mode, accessible.
- No generic errors — resilient fallbacks deliver real data.

### Observability, Evaluation & Self-Improvement
- Full LangSmith tracing (every agent hop, tool call, retrieval).
- RAGAS (faithfulness, relevance, context precision/recall) + custom metrics (citation presence, effective monthly, directness, no non-active).
- Golden dataset (50+ curated cases across personas/journeys; expandable).
- Built-in `.claude/` automations for continuous code + agent QA (see below).

### Production & DevEx
- **No-Docker local run** via `dev-env-setup` skill (Python 3.12 venv, services, npm with peer flags).
- Full production stack: Dockerfiles, docker-compose (Postgres/Redis/Chroma), k8s manifests, Terraform (AWS EKS/RDS/ElastiCache), GitHub Actions (CI lint/test/build + deploy).
- Security: PII masking, rate limiting, prompt injection protection, input validation.
- .env-driven (never hardcode keys/prices).

---

## Quickstart (No Docker — Recommended)

**Prerequisites** (macOS/Linux):
- Python 3.12 (via `brew install python@3.12` or equivalent)
- Node 20+ + npm
- Homebrew (for Postgres/Redis on mac)
- Git

### 1. One-Command Local Setup (via Claude Skill)
```bash
# After cloning
cp .env.example .env   # Edit: add real OPENAI_API_KEY (or Anthropic) for full LLM power; placeholder works with fallbacks
```

Use the baked-in Claude automation:
```bash
# In Claude Code / Cursor / etc.
claude --skill dev-env-setup
# Or follow the embedded script in .claude/skills/dev-env-setup/SKILL.md
```

This handles venv, deps, services, DB creation, npm with legacy peer deps, validation.

### 2. Manual (if not using skill)
```bash
# Backend (Python 3.12 recommended)
cd backend
python3.12 -m venv .venv && source .venv/bin/activate
pip install --upgrade pip
PYO3_USE_ABI3_FORWARD_COMPATIBILITY=1 pip install -r requirements.txt

# Services (macOS example)
brew services start postgresql@16
brew services start redis

# DB (idempotent)
psql -d postgres -c "CREATE USER telecom WITH PASSWORD 'telecom_secure_password_change_in_prod';" || true
psql -d postgres -c "CREATE DATABASE telecom_copilot OWNER telecom;" || true

# Seed vector store (Chroma local)
python -m app.rag.ingestion

# Run backend
uvicorn app.main:app --reload   # http://localhost:8000/docs

# Frontend (new terminal)
cd frontend
npm install --legacy-peer-deps
npm run dev                     # http://localhost:3000
```

### 3. Use the Product
1. Open http://localhost:3000/onboarding
2. Select persona + details (lines, budget, phones, usage) → Continue
3. In Chat, describe your situation naturally. The full agent graph (with real-time research + TCO + critic) runs.
4. Expect proactive, cited, effective-cost recommendations with links.

### 4. Evaluation & QA (via automations)
```bash
# Run agent-qa skill (recommended)
claude --skill agent-qa

# Or manual
make test
make eval
cd backend && PYTHONPATH=. python -m app.evaluation.run_ragas
```

### 5. Using Built-in Claude Code Automations
- **Hooks** (in `.claude/settings.json`): Auto-format/lint/test on file edits. Pre-block dangerous edits to .env or agent cores.
- **Skills**: `/dev-env-setup`, `/agent-qa`
- **Subagents**: Spawn `langgraph-agent-reviewer` + `fullstack-qa-reviewer` in parallel for code reviews.
- **MCP**: Add context7 + Playwright via your Claude Code config (see `.claude/mcp.json` example).

See `.claude/` folder and `docs/CLAUDE_AUTOMATIONS.md` for details.

---

## Architecture

### High-Level System
```
User (Browser)
   ↓
Next.js 15 Frontend (onboarding, streaming chat, rec cards, comparisons, TCO displays)
   ↓ (SSE / REST)
FastAPI Backend (chat router with resilient graph execution + fallbacks)
   ↓
LangGraph Multi-Agent Orchestrator (17+ nodes + Critic)
   ├── Gateway / Safety Guard
   ├── Intent Extraction + Planner
   ├── Retrieval (hybrid seed + real-time research)
   ├── Personalization + Specialists (Device, Offer, Coverage, Eligibility, CostOpt)
   ├── Recommendation + Comparison Table
   ├── Synthesizer + **Critic** (reflection)
   ├── Evaluation Node + Confidence Scorer
   └── Human Handoff (if needed)
   ↓ (tools)
Research Tools (DDG free search + page fetch + factual extraction + per-session cache)
Curated Seed (visible/active plans, devices, promos, trade-ins)
Memory (Redis short-term convos/cache; Postgres long-term profiles/recs/feedback)
Vector (Chroma local / Pinecone prod) with strict one-object-per-chunk
LLM (OpenAI primary; Anthropic supported; graceful fallbacks)
Observability (LangSmith traces)
```

**Data Flow (Research + Grounding)**:
1. Curated seed (JSON with `visible`, `active`, `last_verified`, `source_url`, `credit_schedule_months`).
2. Live research: Free search (DuckDuckGo) → targeted public carrier pages → parse → structured offers with citations.
3. Hybrid in agents: Prefer live for promos/trade-ins; seed for stable plan/device data.
4. All outputs: `source_url` + `as_of`. UI renders as hyperlinks + disclaimers.

**State Machine**: Strongly typed `TelecomCopilotState` (TypedDict + Pydantic). No node name collisions with state keys. Reducers for messages.

See `docs/ARCHITECTURE.md` for full Mermaid diagrams (system, agent graph with critic, data flow, memory layers, deployment).

---

## Multi-Agent System (17+ Agents + Critic)

The system is a **deterministic, observable state machine** on LangGraph with strong enterprise controls.

### Core Nodes (in execution order)
1. **Gateway** — Session, rate limit, basic safety pre-filter.
2. **Safety Guard** — PII masking, injection detection, output safety.
3. **Intent Extraction** — Structured needs (persona, lines, budget, usage, devices, travel, eligibility signals) via LLM + heuristic fallback.
4. **Planner** — Dynamic plan for specialist routing (always retrieval + personalization; conditional device/offer/coverage/eligibility/cost based on intent).
5. **Retrieval** — Hybrid (vector + keyword) over authoritative chunks + live research tools.
6. **Personalization** — Merge persona, profile, history, constraints.
7–11. **Specialists** (parallel-friendly):
   - Device (compatibility, current phone analysis, upgrade pathing)
   - Offer (promos, bundles, financing, trade-in stacking)
   - Coverage (ZIP-level, rural/urban, roaming)
   - Eligibility (military/55+/student/first-responder verification + stacking)
   - Cost Optimization (TCO calc using `calculate_simple_tco`)
12. **Recommendation** — Ranked options with effective monthly, benefits, tradeoffs, citations.
13. **Comparison Table** — Objective multi-plan/device view with TCO dimensions + winner rationale.
14. **Synthesizer** — Empathetic, direct final response (first-pass from initial query, effective costs, sources + dates + links, disclaimers).
15. **Critic (Reflection)** — Self-critique on factuality, directness, citations, TCO completeness, no ambiguity. Appends findings; enables self-improvement.
16. **Evaluation Node** — Offline RAGAS + custom metrics (can be triggered in CI or on feedback).
17. **Confidence Scorer** — Scores output; triggers Human Handoff if low or policy requires.
18. **Human Handoff** — Graceful escalation with full context package.

**Communication**: Pure structured JSON/dicts over `TelecomCopilotState`. No free-form natural language between agents except final synthesis.

**Enterprise Patterns Applied**:
- Reflection/critique loop (Critic node).
- Human-in-the-loop (escalation).
- Tool use with validation + fallbacks.
- Structured outputs everywhere.
- Observability at every hop.
- Safety as first-class nodes.
- Evaluation as first-class (not afterthought).

Full specs + Mermaid diagram in `docs/AGENT_WORKFLOWS.md` and `docs/ARCHITECTURE.md`.

---

## Real-Time Research & Grounding (USP)

See detailed implementation in `backend/app/tools/telecom_tools.py` (research_current_promos, research_trade_in_values, calculate_simple_tco) and `app/rag/`.

- **Curated Layer**: `data/seed/*.json` — one business object per file, with `active`/`visible`, `last_verified`, `source_url`, `credit_schedule_months`, eligibility tags.
- **Live Layer**: Free DuckDuckGo search for discovery → direct fetch of public offer/trade pages (respecting terms) → structured extraction (LLM only for parsing fetched text; strict "verified facts only" prompt). Per-session Redis cache.
- **Guarantees**: Never fabricate. If uncertain → empty or nearest verified info + "verify on source". All recs carry citations.

This is why the system can claim "right now" accuracy while staying safe.

---

## Claude Code Automations (Self-Improving DevEx)

The project ships with production-grade Claude Code setup so development and maintenance are as high-quality as the product itself.

- **Hooks** (`.claude/settings.json`): Auto quality gates + protections.
- **Skills** (`.claude/skills/`): `dev-env-setup`, `agent-qa`.
- **Subagents** (`.claude/agents/`): `langgraph-agent-reviewer`, `fullstack-qa-reviewer`.
- **MCP** (`.claude/mcp.json` example): context7 + Playwright.

See dedicated guide: `docs/CLAUDE_AUTOMATIONS.md`.

This is a direct implementation of the claude-automation-recommender output and turns the project into a living, self-auditing system.

---

## Evaluation & Quality Bar

- **Automated**: RAGAS (faithfulness, answer_relevance, context_precision, context_recall) + custom (citation presence, "effective monthly" in output, directness, no non-active, research freshness).
- **Golden Dataset**: `evaluation/golden_dataset.json` (50+ expert cases; target 500+).
- **Continuous**: `agent-qa` skill + subagents run on changes. CI can hook in.
- **Targets (current baseline, improving via automations)**: High faithfulness, 100% citation coverage on recs, no generic errors, proactive first-pass success.

Run via `make eval` or the `agent-qa` skill.

---

## Development & Testing

See `docs/CONTRIBUTING.md` and the `dev-env-setup` skill.

- Local: Use the skill or manual steps above (Python 3.12 + services).
- Quality: Hooks enforce formatting/linting/tests on edit.
- Testing: `make test`, graph smoke, tool tests, RAGAS.
- Agent changes: Always run `/agent-qa` + spawn reviewers.
- No Docker required for daily work (Dockerfiles still provided for prod parity).

---

## Deployment

- **Local**: As above (or `make docker-up` if you prefer containers).
- **Production Reference**: k8s/ (base + overlays), terraform/ (EKS, RDS, ElastiCache, ECR), GitHub Actions (ci.yml + deploy-aws.yml).
- Secrets: Via env / AWS Secrets Manager (never commit real keys).
- Scaling: Stateless API workers; Redis for session; vector index sharding possible.

See `docs/DEPLOYMENT.md`.

---

## Security, Compliance & Safety

- PII masking before LLM or logs.
- Prompt injection & jailbreak detection (Safety Guard node).
- Rate limiting, input validation (Pydantic).
- Only public/visible data; strong disclaimers.
- Audit trail via LangSmith traces + persisted feedback/recs.
- Designed for regulated verticals (eligibility, visible pricing, citations).

See `docs/SECURITY.md`.

---

## Roadmap & Best Course of Action

**Short-term (to lock in quality)**:
- Real carrier API integrations (or scheduled scraping with change detection) for true live pricing.
- Expand golden dataset + raise RAGAS thresholds.
- Wire more MCPs (e.g., real DB MCP for Postgres in dev).
- Add voice interface or advanced what-if simulator in UI.

**Medium-term**:
- Self-improvement loop: Feedback → prompt/seed/golden updates via agent-qa.
- A/B testing framework for recommendation strategies.
- Multi-language (Spanish first).
- Advanced memory (long-term user profiles with vector summaries).

**Best Course of Action** (recommended):
1. Set a real LLM key and test end-to-end chat flows.
2. Run the full `agent-qa` skill + subagent reviewers on the current codebase.
3. Use `dev-env-setup` for any new contributor/machine.
4. Treat the .claude/ automations as first-class: they are what keep the system from regressing and allow rapid safe iteration.
5. For production: Harden research (add rate limiting, source allow-list), add monitoring/alerts on RAGAS scores or low confidence, implement proper secrets + WAF.
6. Contribute back: The automations + critic + research patterns are reusable for other regulated recommendation domains.

This project demonstrates what a modern, agentic, Claude-augmented recommendation system looks like when built with production rigor instead of demo shortcuts.

---

## Contributing

See `docs/CONTRIBUTING.md`.

- Use the baked-in automations (hooks will catch most issues).
- Run `/agent-qa` before opening PRs.
- All changes must preserve factual grounding, citation requirements, and "never generic error" resilience.

---

## License & Acknowledgments

Internal / reference implementation. Sample data is synthetic but modeled on real visible public offers (as of mid-2026).

Built with:
- LangGraph / LangChain for the agentic core
- Next.js 15 + React 19 for the consumer UX
- FastAPI for the resilient backend
- Claude Code automations for self-improving dev velocity

Special thanks to the patterns from the claude-automation-recommender skill that were fully incorporated to make this system maintainable at enterprise (or higher) standards.

---

*Last updated: 2026-06-11 (complete docs refresh + all automations + critic + resilient factual core).*
*This is a living reference for high-quality multi-agent recommendation systems.*