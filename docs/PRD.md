# Product Requirements Document (PRD) — Telecom AI Copilot

**Version**: 1.0  
**Date**: 2026-06-11  
**Status**: Approved & Implemented (with Claude Code automations and enterprise enhancements)  
**Owner**: Telecom AI Copilot Team

---

## 1. Executive Summary

Telecom AI Copilot is a **production-grade, multi-agent AI recommendation and guidance platform** for US consumers navigating mobile carriers (Verizon, T-Mobile, AT&T + Visible).

It is explicitly **not a support bot**. It is a strategic decision-support system that reduces complexity and decision fatigue by delivering:
- Objective, source-grounded comparisons
- Transparent Total Cost of Ownership (TCO) including device financing and trade-ins
- Personalized recommendations aligned to real user constraints (budget, usage, eligibility, location, current devices)
- Direct, proactive, cited answers with strong "verify on source" guardrails

The system is built to **enterprise standards and beyond** using LangGraph for deterministic multi-agent orchestration, real-time factual research, rigorous evaluation (RAGAS + golden dataset), safety layers, and baked-in Claude Code automations for self-auditing development.

**Success Metrics** (target):
- Users receive actionable, cited recommendations on first substantive message (proactive first-pass).
- 100% of recommendations include effective monthly after credits (when devices involved) + source + date + link.
- Never fabricate prices or promos; only visible/active plans from public sources.
- High faithfulness + context recall on RAGAS (target > 0.90).
- Zero "generic engine error" experiences — always deliver grounded results via resilient fallbacks.
- Developer velocity: local no-Docker setup < 5 minutes via skill; changes auto-linted/tested via hooks; agent code reviewed via subagents.

---

## 2. Business Problem & Opportunity

### Problem
US wireless plans are intentionally complex:
- Plans marketed differently across carriers.
- Promotions change frequently and have complex stacking/expiration rules.
- Trade-in values, device financing, and bill credits are opaque.
- Eligibility programs (military, 55+, first responder, student) are under-utilized.
- Coverage, hotspot priority, international roaming, and taxes/fees vary significantly.
- Customers suffer decision fatigue and often choose sub-optimal plans/devices.

Result: High churn, poor customer lifetime value, and widespread distrust of carrier marketing.

### Opportunity
A trusted, third-party "NerdWallet for telecom + Kayak for carriers + expert advisor" that is:
- Grounded in real public data (not carrier marketing).
- Transparent on total cost (not just advertised price).
- Personalized to the individual (not one-size-fits-all).
- Proactive and direct (not chatty or salesy).

This creates a defensible moat through superior data quality, agentic reasoning, evaluation rigor, and user trust.

---

## 3. Target Users & Personas

### Primary Personas (with specific needs)
- **Families (3–8 lines)**: Multi-line discounts, shared data/hotspot, parental controls, device financing for multiple lines.
- **Gen Z / Young Adults**: Unlimited data + streaming bundles, latest aesthetic phones, easy cancellation.
- **Millennials**: Value, flexibility, no long-term contracts, good urban coverage + international.
- **Seniors (55+)**: Simplicity, affordability, large-print bills/app, reliable rural/highway coverage, senior-specific discounts.
- **Hispanic / Bilingual Households**: Bilingual experience preferred; family plans with international calling.
- **Students**: Lowest possible cost, easy BYOD or cheap device deals, month-to-month flexibility.
- **Military / Veterans / First Responders**: Stacking of special discounts, sometimes free lines or enhanced international.
- **Frequent International Travelers**: Strong roaming (no $10/day surprises), eSIM support, good global coverage.
- **Heavy Streamers / Gamers**: High deprioritization thresholds, excellent hotspot data, low-latency 5G.
- **Budget-Conscious / Value Seekers**: Lowest effective monthly after all credits, autopay, and trade-ins.

### Secondary / Edge Cases
- Rural users (coverage priority over price).
- People with specific medical or accessibility needs (large text, simple billing).
- Small businesses (multi-line but different feature needs).
- People switching from MVNOs or prepaid.

---

## 4. Core User Journeys

The system must support these primary flows with a **proactive first-pass answer** from the user's opening message.

1. **New Customer Journey**
   - Carrier selection / comparison
   - Plan recommendation (with TCO)
   - Device recommendation + trade-in evaluation
   - Checkout / activation guidance

2. **Family Optimization Journey**
   - Number of lines + per-person usage profiles
   - Shared plan + device bundle optimization
   - Eligibility stacking (military + autopay + trade-ins)

3. **Upgrade / Trade-in Journey**
   - Current device(s) identification
   - Live trade-in value research across carriers
   - New device + plan fit with net monthly cost after credits

4. **Senior / Simplicity Journey**
   - Age or simplicity signals
   - Simplified plans with real coverage reality for their ZIP
   - Affordability + large-print / easy-bill options

5. **International / Traveler Journey**
   - Travel frequency and destinations
   - Roaming benefit comparison (high-speed GB included, then speed)
   - Best carrier for their pattern (not just cheapest base plan)

6. **Eligibility-Aware Journey**
   - Military / First Responder / 55+ / Student / AARP signals
   - Stacked discounts + special plans
   - Verification guidance

---

## 5. Functional Requirements

### 5.1 Recommendation Engine
- Must understand needs from natural language (lines, budget, current devices, usage, travel, location/ZIP, persona signals).
- Must produce 1–3 ranked options with:
  - Plan + carrier
  - Effective monthly after discounts + typical device credits (TCO)
  - Key benefits
  - Explicit tradeoffs vs alternatives
  - Concrete next actions
  - Citations (source + date + link)
- Must support device + trade-in math.
- Must respect "visible" / public plans and exclude non-active offers.
- Must be proactive: deliver rich answer from first message; ask clarifying questions only when critical info is missing.

### 5.2 Real-Time Research & Data
- Hybrid model: Curated high-quality seed (plans, devices, promos, trade-ins, coverage, FAQs) + live public research.
- Research must be factual: only information explicitly present on carrier pages. If uncertain, do not invent — show nearest verified info or state limitation.
- All pricing, promos, and trade values must carry `source_url` + `as_of`.
- Per-session caching for freshness without rate-limit abuse.
- Support for Visible as lower-cost Verizon-network alternative (shown only when budget/cheap signals or explicitly as postpaid alternative).

### 5.3 Comparison & Explainability
- Side-by-side comparison of 2–4 options with winner/loser per dimension (including TCO).
- Explicit "why this over the others" language.
- 12/24/36-month cost views where relevant.

### 5.4 Memory & Personalization
- Short-term (Redis): Conversation history, temporary research cache.
- Long-term (Postgres): User profile (persona, preferences, past recs, feedback), recommendation history.
- Personalization must consider family size, budget sensitivity, coverage priority (rural vs urban), device preference, eligibility status, previous recommendations.

### 5.5 Safety, Compliance & Trust
- PII masking before any LLM call or logging.
- Prompt injection / jailbreak detection.
- Never recommend non-active or non-visible plans.
- Strong, always-visible disclaimers with direct links to source.
- Human escalation path when confidence is low or policy requires.
- Auditability: every recommendation carries citations and trace ID.

### 5.6 Evaluation & Quality
- Automated RAGAS (faithfulness, relevance, context precision/recall) + custom metrics (citation presence, effective monthly shown, directness, no non-active plans, research freshness).
- Curated golden dataset covering all personas and journeys (target 500+ cases).
- Continuous improvement loop via feedback + `agent-qa` automation.

### 5.7 Frontend (Next.js 15)
- Modern SaaS experience: onboarding, streaming chat, rich recommendation cards, dynamic comparisons, recommendation summary, checkout guidance.
- Must surface effective monthly, sources as hyperlinks, disclaimers, and "live research used" indicators.
- Responsive, dark mode, accessible (WCAG 2.2 AA target).
- No generic error states — always deliver useful grounded data.

### 5.8 Backend & APIs
- FastAPI with Pydantic validation.
- Streaming `/chat` (SSE) + non-streaming path.
- Ground-truth endpoints (`/plans`, `/devices`, `/compare`).
- Feedback collection for eval loop.
- Health, readiness, and observability endpoints.

### 5.9 Observability & Ops
- Full LangSmith tracing of every agent step and tool call.
- Structured logging.
- Metrics on recommendation quality (via eval pipeline).
- Production deployment (k8s + Terraform reference) with secrets management.

---

## 6. Non-Functional Requirements

- **Reliability**: Chat endpoint must never return a useless "try again later" error. Resilient fallbacks to deterministic high-quality recommendations from curated + live data must always be available.
- **Factual Integrity**: Zero tolerance for fabricated prices or promotions. System must prefer "I don't have verified current data for X" over guessing.
- **Performance**: First substantive response in < 8–12 seconds for typical queries (research + graph). Streaming for perceived speed.
- **Scalability**: Stateless workers + Redis/Postgres for state. Vector store sharded by carrier/effective date in production.
- **Security**: PII never reaches LLM or logs unmasked. Rate limiting. Prompt injection defense.
- **Maintainability**: Full Claude Code automations (hooks, skills, subagents) so the project is self-auditing. Clear separation between curated seed and live research.
- **Compliance**: Designed for regulated vertical (eligibility verification, visible pricing, audit trails via citations + traces).
- **Accessibility & Inclusivity**: Bilingual-ready architecture; support for seniors and accessibility needs.

---

## 7. Data Strategy

- **Curated Seed** (`data/seed/`): High-quality, versioned, one-business-object-per-chunk JSON for plans, devices, promotions, trade-ins, coverage, FAQs. Must include `visible`, `active`, `last_verified`, `source_url`, eligibility tags, credit schedule info.
- **Live Research**: Automated, real-time fetching from public carrier marketing/offer/trade pages using free search + direct fetch + factual extraction. Per-session cache. Respects robots/terms.
- **Never**:
  - Hardcode current prices or promos in prompts or code.
  - Present non-visible or non-active offers as current.
  - Invent trade-in values or credit mechanics.

---

## 8. Multi-Agent Architecture (LangGraph)

The system is a **deterministic, observable state machine**.

**State**: `TelecomCopilotState` (TypedDict with Pydantic models). All inter-agent communication is structured.

**Nodes** (current production set — 17 + Critic):
- Gateway, Safety Guard, Intent Extraction, Planner, Retrieval, Personalization, Device, Offer, Coverage, Eligibility, Cost Optimization, Recommendation, Comparison Table, Synthesizer, **Critic** (reflection), Evaluation Node, Confidence Scorer, Human Handoff.

**Key Patterns**:
- Planner decides specialist routing dynamically.
- Research is always a hybrid of curated + live.
- Critic node after Synthesizer for self-critique (factuality, directness, citations, TCO).
- Confidence + Human Handoff as safety net.
- Evaluation as first-class (not bolted on).

Full node responsibilities, prompts, and Mermaid diagrams are in `docs/ARCHITECTURE.md` and `docs/AGENT_WORKFLOWS.md`.

---

## 9. Technology Stack

**Frontend**: Next.js 15 (App Router), TypeScript, React 19 RC, Tailwind + shadcn-inspired components, Framer Motion, Recharts, sonner.

**Backend**: Python 3.12 (pinned for compatibility), FastAPI, Pydantic v2, LangGraph + LangChain (OpenAI primary, Anthropic supported), asyncpg + SQLAlchemy, Redis, Chroma (local) / Pinecone (prod).

**Data & Eval**: Curated seed JSON, RAGAS, pytest + vitest, golden dataset.

**Infra**: Docker (optional), Kubernetes manifests, Terraform (AWS reference), GitHub Actions, Makefile.

**Observability**: LangSmith (primary), structured logs.

**Claude Code Integration**: Full `.claude/` setup (settings.json hooks, skills, subagents, mcp.json) per claude-automation-recommender recommendations.

---

## 10. Success Metrics & KPIs

- **User**: % of sessions that receive a cited, effective-monthly recommendation on first turn. NPS / "would use again" proxy via feedback.
- **Quality**: RAGAS scores (faithfulness, context recall), citation coverage = 100% on recs, hallucination rate near 0% on golden set, "effective monthly" present when relevant.
- **Reliability**: 0% generic error rate on chat; fallback path always delivers useful grounded data.
- **Business**: (Future) affiliate conversion, time-to-decision, reduction in "wrong plan" churn.
- **Dev**: Time to productive local env (< 5 min via skill), % of changes that pass agent-qa + subagent review before PR, regression rate on factual/citation behavior.

---

## 11. Scope & Out of Scope (v1)

**In Scope**:
- Core chat + recommendation engine with real-time research, TCO, citations.
- Onboarding, rich UI cards, comparisons.
- Evaluation pipeline + golden dataset.
- Local dev experience with Claude automations.
- Production deployment reference (k8s + Terraform).
- Safety, observability, basic memory.

**Out of Scope (v1, future)**:
- Real carrier affiliate APIs or authenticated offers (use public data only).
- Voice interface, mobile apps.
- Full account linking or bill upload.
- Automated plan switching on user's behalf.
- B2B/enterprise admin portal.

---

## 12. Risks & Mitigations

- **Data staleness / carrier page changes**: Mitigation — hybrid curated + live, per-session cache, strong "verify on source" UX, critic + eval checks.
- **LLM cost / rate limits / key issues**: Mitigation — deterministic fallback path that still delivers high-quality grounded recs; research uses free tools first.
- **User distrust of "AI" recommendations**: Mitigation — extreme transparency (every number has a source link + date), critic for self-critique, never over-claim.
- **Regulatory / compliance risk**: Mitigation — only visible plans, eligibility notes, disclaimers, audit logs via traces + citations.
- **Complex state / graph bugs** (e.g., node name vs state key collisions): Mitigation — subagent reviewers + `agent-qa` skill + hooks + typed state contracts.

---

## 13. Future Phases (Post v1)

- Deeper real-time carrier data partnerships.
- Self-improving loop (feedback → prompt/seed/golden updates).
- Advanced memory & long-term personalization.
- A/B testing of recommendation strategies.
- Multi-language + accessibility expansions.
- Voice + embedded experiences.
- B2B2C white-label / affiliate platform.

---

## 14. Appendices

- See `docs/ARCHITECTURE.md` for diagrams and detailed flows.
- See `docs/AGENT_WORKFLOWS.md` for node-by-node responsibilities and Mermaid graphs.
- See `docs/EVALUATION.md` for RAGAS setup and golden dataset schema.
- See `docs/CLAUDE_AUTOMATIONS.md` for how the .claude/ setup works and how it was derived from the claude-automation-recommender.
- See `evaluation/golden_dataset.json` for current test cases.
- See `.claude/` for the living automation configuration.

---

**Approval**

This PRD, combined with the architecture and automation docs, defines the current production system. All changes must preserve factual grounding, citation requirements, resilient "always real results" behavior, and the self-improving Claude automation layer.

*Document maintained alongside the codebase. Last major update: 2026-06-11 (full incorporation of automations + critic + resilient factual core).*