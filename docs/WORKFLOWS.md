# Workflows — Telecom AI Copilot

**Version**: 1.0 | **Last Updated**: 2026-06-11

This document describes the major workflows in the system:

- User decision journeys (how a real person gets value).
- Agent execution workflow (what happens inside the 17+ LangGraph nodes on every chat turn).
- Real-time research workflow (the USP for "right now" factual data).
- Evaluation & self-improvement workflow (how quality is measured and improved).
- Development workflow (how humans + Claude Code automations keep the system healthy).

These are the living processes that make the product "enterprise-beating" on grounding, reliability, and maintainability.

---

## 1. User Decision Workflows (Proactive, Direct, Grounded)

The system is designed so that a user can describe their situation in natural language in the first message and receive a rich, actionable, cited answer immediately.

### 1.1 New Customer / Carrier Selection
**User input example**: "Moving to a new city, never had my own plan before, want unlimited data and the latest iPhone, budget around $80-100/mo after everything."

**System behavior**:
- Intent extraction detects: 1 line, unlimited data priority, device interest (latest iPhone), budget signal.
- Retrieval + live research pulls current visible unlimited plans + iPhone promos/trade values (even though they have no phone to trade yet).
- Specialists (Offer, CostOpt, Device) produce options with effective monthly (plan only, or plan + device financing).
- Synthesizer + Critic produce a direct first-pass response with 2-3 ranked options, effective costs, tradeoffs (e.g., "T-Mobile often has the strongest current device promos; Verizon has better rural coverage if you ever leave the city"), citations with links + dates, and clear next actions ("Confirm your exact ZIP for coverage", "If you have a trade-in phone, tell me the model for precise math").
- UI: Rich cards with "effective monthly", source links, "as of" dates, strong disclaimer.

**Key quality bars enforced**: First-pass usefulness, effective cost shown, citations + links, no leading questions unless critical info is truly missing.

### 1.2 Family Optimization
**User input example**: "Family of 4, wife and I stream a lot, kids game on phones and sometimes hotspot, two iPhone 14s to trade, total around $200-220/mo."

**System behavior**:
- Detects multi-line, high data + gaming + hotspot, trade-ins, budget.
- Live research for current family promos + trade-in values on iPhone 14 → iPhone 17 / Galaxy S26.
- Cost Optimization + Recommendation produce per-line effective costs after trade-in credits (often the "4 lines for $X" headline is misleading once you factor in device payments).
- Comparison table shows TCO across carriers for the exact scenario.
- Response is direct: ranked options with exact effective monthly after credits, which carrier wins on hotspot priority vs rural, links to the actual visible promos used.

### 1.3 Upgrade / Trade-in
**User input example**: "I have an iPhone 14, want to upgrade, on Verizon now, open to switching if the deal is good."

**System behavior**:
- Research tools are called for current trade-in values on iPhone 14 across carriers + the promos that apply when trading to iPhone 17 / Galaxy S26 on each visible plan tier.
- Device + Offer + CostOpt specialists produce net monthly cost after trade-in credits (instant + bill credits over 24/36 months).
- Response shows the real net cost (not the "phone on us" marketing headline) and which carrier currently has the best stacking for that specific trade-in.

### 1.4 Senior / Budget / Eligibility
**User input example**: "I'm 68, live outside Bozeman, only need calls and texting, want the cheapest unlimited plan possible."

**System behavior**:
- Eligibility + Coverage specialists surface 55+ / senior plans + real coverage notes for the ZIP.
- Cost Optimization shows the lowest effective options that still meet "unlimited talk/text, light data".
- Response is simple and direct, with the coverage reality check and the link to verify the senior discount process.

### 1.5 Visible as Alternative
The system only surfaces Visible when the query has budget/cheap/alternative signals (per user requirement). It is presented as a lower-cost Verizon-network option, not as a flagship postpaid replacement.

---

## 2. Agent Execution Workflow (What Happens on Every Chat Turn)

See `docs/AGENT_WORKFLOWS.md` for the detailed node-by-node version with data contracts and prompt references.

**High-level guaranteed order** (deterministic skeleton):

Gateway → Safety Guard → Intent Extraction → Planner → Retrieval (curated + live research) → Personalization → Specialists (Device/Offer/Coverage/Eligibility/CostOpt) → Recommendation → Comparison Table (if useful) → Synthesizer → **Critic** (reflection on factuality/directness/citations/TCO) → Evaluation (light) → Confidence Scorer → (Human Handoff or final response to user)

**Critical resilience rule** (implemented in `chat.py`):
If the full graph run throws for any reason (LLM outage, research failure, transient error), the endpoint falls back to a high-quality deterministic path:
- `get_plans(...)`
- `calculate_simple_tco(...)` for each
- `research_current_promos(...)` / trade-in research where relevant
- Build proper `Recommendation` objects with effective monthly, source, as_of, citations
- Return a useful response

This is why users should **never** see the old generic "I'm having trouble reaching the recommendation engine" message after the fixes.

**Observability**: Every step above is traced in LangSmith with the `trace_id` returned to the client.

---

## 3. Real-Time Research Workflow (The USP)

1. **Discovery**: Free DuckDuckGo search for the carrier + "unlimited plans" / "trade in" / "current promo" + device hints.
2. **Targeted Fetch**: Direct HTTP GET of known public pages (offers, plans, trade-in) with a polite User-Agent. Only public marketing/offer/trade pages.
3. **Factual Extraction**: The fetched text is fed to the configured LLM (via LangChain) with a prompt that says "ONLY extract verified information that is explicitly present in the provided text. Never invent numbers or dates."
4. **Hybrid Merge**: Live results are merged with the curated seed (which has stable plan/device definitions + `visible`/`active` flags).
5. **Caching**: Results are cached in Redis under a per-session key for the duration of the conversation (or a short global TTL). This gives freshness without hammering carrier sites on every turn.
6. **Citation**: Every piece of live data carries the exact `source_url` it came from + the `as_of` timestamp.

**Guardrails** (enforced in code + Critic + subagents):
- Never present non-visible or non-active plans as current.
- If the live page is ambiguous ("see store for exact"), either surface the mechanics that *are* stated or clearly note the limitation.
- Research tools can return empty. Callers must not invent data to fill the gap.

This is what allows the claim of "crafted for US market right now" while staying safe and auditable.

---

## 4. Evaluation & Self-Improvement Workflow

**Continuous loop**:

1. **Change** (code, prompt, seed, research logic, TCO math, frontend display).
2. **Automated Gates**:
   - Hooks (lint/format/test on edit).
   - `agent-qa` skill (full test suite + RAGAS + custom factual/citation/directness checks + graph integrity).
   - Parallel subagents (`langgraph-agent-reviewer` + `fullstack-qa-reviewer`) for deep specialized review.
3. **Runtime Signals**:
   - Critic node findings on every turn.
   - Confidence scores.
   - User feedback (rating + comment) tied to `trace_id` and specific recommendations.
4. **Improvement Actions**:
   - Expand golden dataset with new hard cases.
   - Refine prompts or research parsing.
   - Add more reflection or critic rules.
   - Update seed with newly verified visible offers.
5. **Re-measure**: Run `agent-qa` + subagents again.

**Key artifacts**:
- `evaluation/golden_dataset.json`
- RAGAS + custom checks in `app/evaluation/` and the `agent-qa` skill.
- Critic node (`nodes/critic.py`).
- Persisted feedback in Postgres.

This loop is what keeps the system from rotting and allows it to demonstrably improve on the metrics that matter (faithfulness, citation coverage, "effective monthly" presence, directness, no non-active plans).

---

## 5. Development Workflow (Using the Baked-In Automations)

**Daily / small change**:
1. Make edit.
2. Hooks auto-run ruff/black/eslint/prettier + relevant tests.
3. If it touches agents/research/prompts/eval → run `claude --skill agent-qa`.
4. Commit. Open PR with description of user-visible impact.

**Agent / graph / research / prompt heavy change** (the high-risk areas):
1. Make the change.
2. Run `claude --skill agent-qa`.
3. Spawn in parallel:
   ```
   Use langgraph-agent-reviewer and fullstack-qa-reviewer on the changes.
   ```
4. Address all P0/P1 findings (especially state hygiene, factual grounding, citation enforcement, test coverage, UI display of TCO/sources).
5. Re-run `agent-qa`.
6. Only then open PR.

**New machine / contributor / after long break**:
- Run `claude --skill dev-env-setup` (or follow the script). This is the documented way to get a working environment without Docker.

**Before release / major demo**:
- Run full `agent-qa`.
- Have the subagents review the diff since last release.
- Verify a sample of golden cases manually in the live UI.
- Check that research is returning fresh citations for the major carriers.

**Incident / user reports bad recommendation**:
- Look up the `trace_id`.
- Reproduce with the same query.
- Run the relevant subagent + `agent-qa` focused on that area.
- Either fix the root cause (prompt, research, seed, TCO logic) or improve the golden dataset + critic rules so it doesn't happen again.

This workflow is deliberately agentic and automated. It is the practical implementation of the claude-automation-recommender output and is a large part of what makes sustained high quality possible.

---

## 6. Deployment & Release Workflow

- Code changes go through the development workflow above + normal CI (lint, test, build).
- Production images are built from main after quality gates.
- Deploy via the existing k8s manifests + Terraform (or your GitOps tool).
- After deploy: spot-check a few golden cases in the live environment + verify LangSmith traces are flowing.
- Monitor fallback rate, confidence distribution, and user feedback. Feed anything interesting back into the golden dataset or `agent-qa`.

Rollback is by deploying a previous known-good image tag (the resilient fallback path means even a bad deploy is unlikely to produce completely useless responses).

---

## 7. How These Workflows Support "Beats Enterprises"

- **User never gets a useless answer** (resilient chat + deterministic high-quality fallback).
- **Every answer is auditable** (source + date + link on every rec; full trace available).
- **Quality is measured and enforced** (RAGAS + customs + Critic + golden + `agent-qa` skill + subagents), not hoped for.
- **The system improves itself** (feedback + critic findings + automated QA loops feed prompt/seed/eval improvements).
- **Development doesn't regress quality** (hooks + skills + subagents make the "nightmare" of manual setup and missed regressions go away).
- **Real-time factual research + TCO + direct responses** are first-class and protected by the evaluation framework.

These workflows are not documentation theater — they are the operating system that keeps the multi-agent recommendation engine at a higher standard than typical enterprise copilots.

See also:
- `docs/ARCHITECTURE.md` (diagrams)
- `docs/AGENT_WORKFLOWS.md` (node details + critic)
- `docs/CLAUDE_AUTOMATIONS.md` (how to use the automations day-to-day)
- `docs/EVALUATION.md` (metrics and golden dataset in depth)
- `docs/PRD.md` (the user contract these workflows exist to deliver)