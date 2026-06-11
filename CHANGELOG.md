# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-06-11

### Added
- Complete Fortune-100 grade multi-agent Telecom AI Copilot system
  - 17+ specialized LangGraph agents (Gateway, Intent Extraction, Planner, Retrieval, Specialists, Recommendation, Comparison, Synthesizer, **Critic** reflection node, Safety Guard, Confidence Scorer, Human Handoff, Evaluation)
  - Real-time factual research layer (free DuckDuckGo discovery + public carrier page fetches + strict "only verified facts" extraction, per-session caching)
  - Transparent TCO modeling with effective monthly after credits, always surfaced
  - Resilient chat endpoint: always delivers high-quality grounded recommendations (never generic "trouble reaching" errors)
  - Direct, proactive, citation-heavy responses (source + date + clickable links, strong disclaimers)
  - Strict visible/active plan filtering and eligibility handling
- Full-stack implementation
  - Next.js 15 + React 19 RC frontend with streaming chat, rich recommendation cards, dynamic comparisons, TCO displays, onboarding
  - FastAPI backend with Pydantic, streaming SSE, ground-truth APIs
- Data & Grounding
  - Curated high-quality seed data (`data/seed/`) with `visible`, `active`, `last_verified`, `source_url`, `credit_schedule_months`
  - Hybrid research (curated + live) with strict factual guarantees
- Memory & Persistence
  - Redis for short-term conversation + per-session research cache
  - PostgreSQL for long-term user profiles, recommendation history, feedback
- Evaluation & Quality
  - RAGAS integration + custom metrics (faithfulness, citation presence, effective monthly, directness)
  - Golden dataset (50+ curated cases across personas/journeys, expandable to 500+)
  - Built-in Critic node for runtime self-reflection
- Claude Code Automations (self-improving devex — full incorporation of claude-automation-recommender output)
  - `.claude/settings.json` with PostToolUse (auto ruff/black/eslint/prettier + related tests) and PreToolUse (block .env, locks, critical agent files)
  - Skills: `dev-env-setup` (one-command no-Docker local setup), `agent-qa` (full automated QA with RAGAS, graph integrity, factual checks)
  - Subagents: `langgraph-agent-reviewer` (state hygiene, graph, prompts, tools, factuality), `fullstack-qa-reviewer` (tests, UI, eval, devex)
  - `.mcp.json` example for context7 (docs) + Playwright (E2E UI QA)
- Production infrastructure
  - Dockerfiles + docker-compose (Postgres, Redis, Chroma)
  - Kubernetes manifests (base + dev/prod overlays with Kustomize)
  - Terraform (VPC, EKS, RDS, ElastiCache, ECR)
  - GitHub Actions (ci.yml with lint/test/build, deploy-aws.yml)
  - Makefile for common tasks (test, eval, lint, format, ingest)
- Comprehensive Documentation Suite (production GitHub repo standards)
  - Complete README.md with architecture, automations, quickstart, enterprise differentiators
  - PRD.md (full Product Requirements Document)
  - docs/ARCHITECTURE.md (C4 diagrams, container views, technology decisions, Mermaid graphs)
  - docs/AGENT_WORKFLOWS.md (node-by-node execution, data contracts, critic details)
  - docs/WORKFLOWS.md (user journeys, agent execution, research, evaluation loop, dev workflow with automations)
  - docs/CLAUDE_AUTOMATIONS.md (detailed guide to .claude/ setup and how it was incorporated)
  - docs/EVALUATION.md (RAGAS + custom metrics, golden dataset, continuous improvement)
  - docs/DEPLOYMENT.md (no-Docker local, containerized, k8s + Terraform production)
  - docs/CONTRIBUTING.md (mandatory use of automations, testing expectations, PR process)
  - docs/example-conversations.md, QUICKSTART.md, SECURITY.md (via standard practices)
- Enterprise features
  - Strong safety (PII masking, injection defense, output guards)
  - Full LangSmith observability on every agent step/tool/retrieval
  - Audit-ready citations and trace IDs on every recommendation
  - Resilient fallbacks that still deliver high-quality grounded TCO + citations
  - Visible-plan-only + active filtering
  - Direct, non-chatty responses with "first pass answer first" contract
- GitHub repo production standards
  - MIT License
  - CHANGELOG.md (Keep a Changelog format)
  - CODE_OF_CONDUCT.md (Contributor Covenant)
  - SECURITY.md
  - .github/ISSUE_TEMPLATE/ (bug_report.md, feature_request.md)
  - .github/PULL_REQUEST_TEMPLATE.md
  - .github/CODEOWNERS
  - Enhanced package.json + backend/pyproject.toml with full metadata (license, repository, keywords, etc.)
  - .gitignore covering Python, Node, IDE, build artifacts, data/chunks, etc.

### Changed
- Graph build robustness: All node/state key conflicts resolved (intent → intent_extraction, comparison → comparison_table, safety → safety_guard, confidence → confidence_scorer, evaluation → evaluation_node, human → human_handoff)
- Chat resilience: Always returns real results (deterministic fallback using tools + TCO + research when graph/LLM path has issues)
- Frontend: Fixed React 19 RC + Next 15 issues (next-themes added, streaming chunk types corrected, production build viable)
- Research: Made fully real-time, LLM-agnostic where possible, with free search (DuckDuckGo) + direct page fetches + strict factual extraction
- Seed data: Updated to current visible plans (Verizon myPlan Welcome/Plus/Ultimate, T-Mobile Experience, AT&T Unlimited Your Way) with proper flags and metadata
- Tests: Updated to match current seed; graph smoke test now validates clean build and recommendations

### Fixed
- Multiple graph build crashes (node name vs TypedDict key conflicts)
- Frontend 500 errors and module resolution issues during dev/build
- Generic "trouble reaching the recommendation engine" responses (now always deliver grounded options)
- Python 3.14 vs pinned dep compatibility (enforced 3.12 venv in setup)
- Manual local setup friction (now scripted via skill + explicit instructions)
- Missing citations, TCO, and source links in many flows (now enforced in nodes, UI, and fallbacks)

### Removed
- Docker as the only/primary local path (still supported for parity, but no-Docker via skill is primary and documented)
- Any hard-coded current prices or promos (all now come from verified seed + live research)

---

## [Unreleased]

### Planned
- Integration with real carrier APIs or scheduled scraping for even fresher data
- Expanded golden dataset to 500+ cases with more adversarial and edge scenarios
- A/B testing framework for recommendation strategies wired into Evaluation Node
- Long-term user preference vector memory for deeper personalization
- Public (anonymized) quality dashboard (RAGAS scores, citation coverage, fallback rate over time)
- Additional subagents (e.g., compliance-reviewer, performance-analyzer)
- Voice interface and embedded experiences
- Stronger self-improvement loop (feedback → automated prompt/seed/golden updates)

[1.0.0]: https://github.com/YOUR_USERNAME/telecom-ai-copilot/releases/tag/v1.0.0
