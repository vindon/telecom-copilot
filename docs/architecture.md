# Telecom AI Copilot — Architecture Document

**Version**: 1.0 | **Last Updated**: 2026-06-11

This document describes the technical architecture of the enterprise-grade, self-improving multi-agent recommendation system. It is the source of truth for how the 17+ agent LangGraph, real-time research, memory, evaluation, and Claude Code automations fit together.

---

## 1. High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        User (Browser)                        │
│   Onboarding → Streaming Chat → Rich Recommendation Cards   │
│          (Next.js 15 + React 19 RC + Tailwind + Framer)     │
└────────────────────────────┬────────────────────────────────┘
                             │ SSE / REST (with resilient fallback)
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                  FastAPI Backend (port 8000)                 │
│  • Chat router (streaming + non-streaming)                   │
│  • Resilient graph execution + deterministic fallback        │
│  • Ground-truth APIs (/plans, /devices, /compare)            │
│  • Feedback ingestion for eval loop                          │
│  • Health, CORS, rate limiting, PII masking                  │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│              LangGraph Multi-Agent Orchestrator               │
│  (StateGraph with typed TelecomCopilotState + Pydantic)      │
│                                                               │
│  Gateway → Safety Guard → Intent Extraction → Planner        │
│       → Retrieval (hybrid + real-time research)              │
│       → Personalization                                      │
│       → Specialists (Device | Offer | Coverage | Eligibility │
│                        | Cost Optimization — parallel OK)    │
│       → Recommendation + Comparison Table                    │
│       → Synthesizer → **Critic** (reflection)                │
│       → Evaluation Node → Confidence Scorer                  │
│       → (Human Handoff or END)                               │
│                                                               │
│  All inter-node communication = structured dicts / JSON     │
│  No free-form natural language between agents except final  │
└────────────────────────────┬────────────────────────────────┘
                             │ Tool Calls (structured + citations)
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                     Tool & Research Layer                     │
│  • get_plans / get_devices / get_promotions / get_trade_ins  │
│  • get_coverage / get_eligibility / compare_plans            │
│  • calculate_simple_tco (plan + device credits + taxes)      │
│  • research_current_promos (DDG free search + page fetch +   │
│      strict factual extraction; per-session Redis cache)     │
│  • research_trade_in_values (same hybrid approach)           │
│                                                               │
│  Guarantees: only verified facts; source_url + as_of always; │
│  empty or "nearest verified" if uncertain. Never fabricate.  │
└────────────────────────────┬────────────────────────────────┘
                             │
          ┌──────────────────┼──────────────────┐
          ▼                  ▼                  ▼
┌──────────────────┐ ┌──────────────┐ ┌──────────────────┐
│  Curated Seed    │ │  Live Web    │ │  Memory Layer    │
│  (data/seed/*.json)│ │  (DDG + pages)│ │                  │
│  - visible/active│ │  - real-time │ │ • Redis (short-  │
│  - last_verified │ │  - per-session│ │   term convos +  │
│  - source_url    │ │    cache     │ │   research cache)│
│  - credit_schedule│ │              │ │ • Postgres (long-│
│  - eligibility   │ │              │ │   term profiles, │
│                  │ │              │ │   rec history,   │
│                  │ │              │ │   feedback)      │
└──────────────────┘ └──────────────┘ └──────────────────┘

Vector Store (Chroma local / Pinecone prod)
- Strict one-business-object-per-chunk (300-500 tokens)
- Hybrid (vector + BM25) + reranking
- Metadata: carrier, effective_date, eligibility_tags, source

LLM Layer (configurable)
- OpenAI primary (gpt-4o etc.)
- Anthropic supported
- Graceful degradation to deterministic logic when key missing or rate-limited

Observability
- LangSmith (every agent step, tool call, retrieval, final answer)
- Structured logs + trace_id on every response
```

**Key Design Principles**:
- Deterministic control flow (planner + explicit edges) + reflection (critic).
- Strong state hygiene (no node name == state key collisions — enforced by subagents + tests).
- Factual grounding as non-negotiable (research + citations + "if unsure, don't share").
- Resilient by default (chat endpoint never returns useless generic error).
- Self-improving via built-in `.claude/` automations + evaluation loop.

---

## 2. LangGraph Multi-Agent Flow (Detailed)

### Node Execution Order (current production)

1. **gateway** — Initialize session, basic rate limit & safety pre-filter.
2. **safety_guard** — PII masking, injection/jailbreak detection, output safety post-processing.
3. **intent_extraction** — Extract structured `StructuredIntent` (persona, num_lines, budget, usage, current_devices, travel, eligibility signals, raw_query). LLM + strong heuristic fallback.
4. **planner** — Decide which specialists to invoke (always retrieval + personalization; conditional device/offer/coverage/eligibility/cost_opt based on intent signals).
5. **retrieval** — Run hybrid search over curated seed + call live research tools. Merge and dedupe by source.
6. **personalization** — Apply persona, stated preferences, history, constraints into `user_profile`.
7. **device** / **offer** / **coverage** / **eligibility** / **cost_opt** (can run in parallel conceptually) — Specialist logic + live research where relevant.
8. **recommendation** — Produce ranked `Recommendation` objects (with effective monthly after credits, benefits, tradeoffs, citations, source_url, as_of, live_research_used).
9. **comparison_table** — Build objective side-by-side (including TCO dimensions) when multiple strong candidates exist.
10. **synthesizer** — Produce final human-readable response (proactive first-pass from initial message, effective costs, explicit tradeoffs, source citations + dates + links, strong disclaimers).
11. **critic** — Reflection step: score draft on factuality, directness, citation completeness, TCO presence, no ambiguity. Append findings to suggested_actions or final_response for transparency. (Key enterprise agentic pattern.)
12. **evaluation_node** — (Can be triggered on-demand or in CI) Run RAGAS + custom checks against golden dataset.
13. **confidence_scorer** — Compute overall confidence. If below threshold or policy flags, set `requires_human = true`.
14. **human_handoff** — Return graceful escalation payload with full context (intent, retrieved chunks, specialist outputs, trace_id).

**Conditional / Safety Edges**:
- After confidence_scorer: if `requires_human` → human_handoff else END.
- Safety guard can short-circuit early on injection.
- All paths have fallback logic in the chat router so the user never sees a useless error.

**State Contract** (`TelecomCopilotState`):
- All nodes read from and return partial updates to this TypedDict.
- Reducers (e.g., `add_messages`) for conversation history.
- Pydantic models for `intent`, `recommendations`, `comparison`, `user_profile`, `retrieved_context`, etc.
- `current_agent` and `trace_id` for observability.

Full Mermaid diagram of the graph (with critic) is rendered in the README and below.

### Mermaid: Agent Graph (Simplified)

```mermaid
flowchart TD
    A[User Message] --> B[Gateway]
    B --> C[Safety Guard]
    C --> D[Intent Extraction]
    D --> E[Planner]
    E --> F[Retrieval + Real-time Research]
    F --> G[Personalization]
    G --> H1[Device Specialist]
    G --> H2[Offer Specialist]
    G --> H3[Coverage Specialist]
    G --> H4[Eligibility Specialist]
    G --> H5[Cost Optimization]
    H1 & H2 & H3 & H4 & H5 --> I[Recommendation]
    I --> J[Comparison Table]
    J --> K[Synthesizer]
    K --> L[Critic - Reflection]
    L --> M[Evaluation Node]
    M --> N[Confidence Scorer]
    N -->|requires_human| O[Human Handoff]
    N -->|ok| P[END - Return to User]
    
    style L fill:#f9f,stroke:#333
    style F fill:#bbf,stroke:#333
```

(See `docs/AGENT_WORKFLOWS.md` for the detailed per-node Mermaid with inputs/outputs and prompt references.)

---

## 3. Real-Time Research & Tool Architecture

**Research Flow (per approved plan & user comments)**:
1. Free search layer (DuckDuckGo HTML — no key, public, respects terms) for discovery of current visible deals.
2. Direct fetch of known public pages (carrier offers, plans, trade-in).
3. Strict extraction: LLM (via LangChain — supports any configured provider) only for turning raw fetched text into structured JSON. Prompt explicitly says "ONLY verified facts from the provided page text. Never invent."
4. If no LLM key or extraction fails → return empty or nearest verified info from seed + clear note.
5. Always attach `source_url` + `as_of`.
6. Per-session Redis cache (keyed by carrier + device + plan) for freshness without abuse.

**Tool Guarantees** (enforced in code + prompts + subagent reviews):
- Never return non-active or non-visible plans.
- Never invent prices, credit amounts, or expiration dates.
- Always prefer live research for time-sensitive fields (promos, trade values).
- Curated seed is the stable backbone (with `visible`, `active`, `credit_schedule_months`).

**TCO Tool** (`calculate_simple_tco`):
- Inputs: plan dict, optional device, trade-in credit, lines, credit_months.
- Output: plan_monthly_after_discount, device_monthly_after_trade_credits, effective_monthly_with_approx_taxes, first_year_approx, source_note.
- Used by CostOpt specialist and recommendation fallback.

---

## 4. Memory & Personalization Architecture

- **Short-term (Redis)**: Conversation turns (for context), temporary research cache (per-session), rate-limit counters.
- **Long-term (Postgres + SQLAlchemy)**:
  - `UserSession` (profile JSON, created/updated timestamps).
  - `RecommendationHistory` (what was shown, estimated monthly, carrier, plan, data blob, timestamp).
  - `Feedback` (rating, comment, trace_id, linked recommendations).
- Personalization merges: stated intent + stored profile + history of past recommendations + eligibility signals.
- Future: vector summaries of long-term preferences stored in the same vector store used for RAG (for semantic recall of "user hates long contracts" etc.).

---

## 5. Data & Chunking Architecture

**Strict Rule (enforced in chunker + subagent reviews)**:
- One chunk = exactly one business object (Plan, Device, Promotion, Trade-in Program, Coverage Note, FAQ).
- Never split prices, eligibility rules, credit mechanics, or conditions.
- Target 300–500 tokens.
- Rich metadata for filtering: `carrier`, `effective_date`, `eligibility_tags`, `visible`, `active`, `source_url`, `credit_schedule_months`.

Ingestion (`app/rag/ingestion.py` + chunker.py) loads `data/seed/*.json`, applies type-specific chunkers, upserts to vector store (Chroma local or Pinecone).

Retrieval prefers metadata filters (carrier, min_lines, eligibility) before vector similarity.

---

## 6. Evaluation & Self-Improvement Architecture

- **Golden Dataset**: `evaluation/golden_dataset.json` — structured questions with expected intent, grounded plan IDs, and notes.
- **Automated Scoring**: `app/evaluation/run_ragas.py` (faithfulness, relevance, context precision/recall) + custom checks (citation presence, effective monthly present, "direct first-pass", no non-active).
- **Continuous Loop**:
  - `agent-qa` skill runs the above + graph integrity + research freshness checks.
  - Subagents (`langgraph-agent-reviewer`, `fullstack-qa-reviewer`) run in parallel on code changes.
  - Feedback from UI is stored and can be used to expand golden or flag weak prompts.
- **Critic Node**: Runtime reflection that feeds quality signals back into the trace (and can be used to improve prompts over time).

---

## 7. Deployment & Ops Architecture

**Local (no Docker — primary dev path)**:
- Python 3.12 venv + services (Postgres@16, Redis) via brew or equivalent.
- Managed by `dev-env-setup` skill.
- Chroma persists locally in `data/chroma`.

**Production Reference**:
- Kubernetes (base + dev/prod overlays) for backend + frontend.
- Terraform modules: VPC, EKS, RDS (Postgres), ElastiCache (Redis), ECR.
- GitHub Actions: lint/test/build (multi-arch), image push to ECR, deploy hooks.
- Secrets: injected via platform (never in image or repo).
- Observability: LangSmith (agent traces) + platform logs/metrics.

**Graceful Degradation**:
- No LLM key → deterministic high-quality path from seed + TCO + research still works.
- Research unavailable → fall back to curated seed with clear "as of" date.
- Vector store down → tool-based retrieval still functions.

---

## 8. Security & Compliance Architecture

- **Input**: PII regex + best-effort masking before any LLM or log. Rate limiting (per-IP + per-session).
- **Prompts**: Injection detection in safety guard. All prompts contain explicit "only verified facts / cite sources / direct only" rules.
- **Output**: Post-processing safety (apply_output_safety). Critic node catches missing citations or weak disclaimers.
- **Data**: Only public/visible carrier data. No storage of real user PII beyond what is necessary for session (and even that is masked).
- **Audit**: Every recommendation carries `trace_id`, citations, and is persisted (with feedback) for compliance review.
- **Infrastructure**: Non-root containers, network policies in k8s, secrets via platform, WAF recommended in front of public endpoints.

---

## 9. Observability Architecture

- **Primary**: LangSmith — traces every node transition, tool call (including research fetches), LLM call (with model + temperature), retrieval chunks, final state.
- **Secondary**: Structured Python logging (with `trace_id` and `current_agent`).
- **Metrics**: RAGAS scores, citation coverage, confidence distribution, fallback rate (should be near zero in normal operation), user feedback ratings.
- **Tracing in UI**: `trace_id` returned on every chat response for support/debug.

---

## 10. Future Architecture Evolutions (Post v1)

- Deeper MCP integration (real carrier data sources, internal DB MCP for analytics).
- Vector memory for long-term user preferences (semantic recall across sessions).
- Multi-agent reflection loops (multiple critics with different lenses).
- A/B testing framework wired into the Evaluation Node.
- Streaming of partial specialist outputs to the UI for perceived speed.
- Stronger separation of "curated stable" vs "live volatile" data with explicit freshness SLAs.

---

## 11. Diagrams (Mermaid — rendered on GitHub)

### System Context (C4-style)
```mermaid
C4Context
    title System Context — Telecom AI Copilot

    Person(customer, "US Consumer", "Families, Gen Z, Seniors, Military, Travelers, etc.")
    System(copilot, "Telecom AI Copilot", "Multi-agent recommendation engine (LangGraph) + real-time research + TCO + UI")
    System_Ext(verizon, "Verizon", "Public marketing & offer pages")
    System_Ext(tmobile, "T-Mobile", "Public marketing & offer pages")
    System_Ext(att, "AT&T / Visible", "Public marketing & offer pages")
    System_Ext(llm, "LLM Provider", "OpenAI / Anthropic (configurable)")
    System_Ext(langsmith, "LangSmith", "Observability & traces")

    Rel(customer, copilot, "Chats for plan/device advice")
    Rel(copilot, verizon, "Live research (public pages)")
    Rel(copilot, tmobile, "Live research (public pages)")
    Rel(copilot, att, "Live research (public pages)")
    Rel(copilot, llm, "Structured extraction & synthesis")
    Rel(copilot, langsmith, "Traces every agent step")
```

### Container Diagram (High Level)
```mermaid
C4Container
    title Containers — Telecom AI Copilot

    Container_Boundary(frontend, "Frontend") {
        Container(next, "Next.js 15 App", "React 19 RC, Tailwind, streaming chat, rec cards")
    }

    Container_Boundary(backend, "Backend") {
        Container(fastapi, "FastAPI", "Python, resilient /chat, ground-truth APIs")
        Container(graph, "LangGraph Orchestrator", "17+ agents + Critic, typed state")
        Container(tools, "Research & Tools", "Hybrid seed + live DDG/pages, TCO calculator")
    }

    Container_Boundary(data, "Data") {
        ContainerDb(postgres, "Postgres", "Long-term memory, rec history, feedback")
        ContainerDb(redis, "Redis", "Short-term convos + per-session research cache")
        ContainerDb(vector, "Chroma / Pinecone", "RAG chunks (one object per chunk)")
    }

    Container_Ext(carriers, "Carrier Public Sites", "Visible offers, plans, trade values")
    Container_Ext(llm, "LLM", "OpenAI/Anthropic via LangChain")

    Rel(next, fastapi, "SSE + REST")
    Rel(fastapi, graph, "Run copilot graph")
    Rel(graph, tools, "Call research + TCO + curated tools")
    Rel(tools, carriers, "Live fetch (DDG + pages)")
    Rel(tools, vector, "Hybrid retrieval")
    Rel(fastapi, postgres, "Persist recs & feedback")
    Rel(fastapi, redis, "Session history + cache")
    Rel(graph, llm, "Intent, synthesis, extraction (with fallbacks)")
```

(See `docs/AGENT_WORKFLOWS.md` for the detailed agent graph Mermaid and per-node data contracts.)

---

## 12. Technology Decisions & Trade-offs

- **LangGraph over simpler ReAct**: Needed for deterministic routing, parallel specialists, explicit critic reflection, human escalation, and strong state contracts. Essential for regulated recommendation use cases.
- **Hybrid research (curated + live) over pure scraping**: Curated seed gives stability and testability; live layer gives "right now" accuracy. Strict factual rules + citations are non-negotiable.
- **Simple TCO math over full financial model**: Practical and explainable for consumers. Can be extended later with ZIP-level taxes, exact credit schedules, etc.
- **Claude Code automations over manual processes**: Directly addresses the original "grok build nightmares." Hooks + skills + subagents make quality and setup repeatable and self-auditing.
- **Resilient fallbacks everywhere**: The system must never punish the user for transient LLM or research issues. Deterministic high-quality path from seed + TCO + research is a first-class feature.

---

## 13. References

- `docs/PRD.md` — Full product requirements.
- `docs/AGENT_WORKFLOWS.md` — Detailed node responsibilities + per-node Mermaid.
- `docs/CLAUDE_AUTOMATIONS.md` — How the .claude/ setup works and why it was added.
- `docs/EVALUATION.md` — RAGAS, golden dataset, and quality metrics.
- `docs/DEPLOYMENT.md` — k8s, Terraform, local no-Docker, secrets.
- `docs/CONTRIBUTING.md` — How to contribute while respecting the automations and quality bar.
- `.claude/` — Living configuration (settings.json, skills, agents, mcp.json).
- `backend/app/agents/graph.py` + `state.py` — Source of truth for the current graph.
- `evaluation/golden_dataset.json` — Current test cases.

This architecture is designed to be maintainable, auditable, and continuously improvable — the foundation for a system that genuinely beats typical enterprise recommendation experiences on trust, accuracy, and user empowerment.