# Agent Workflows & Detailed Execution — Telecom AI Copilot

**Version**: 1.0 | **Last Updated**: 2026-06-11

This document provides the node-by-node execution details, data contracts, prompt responsibilities, and Mermaid diagrams for the 17+ agent LangGraph system (including the Critic reflection node). It is the companion to `docs/ARCHITECTURE.md`.

---

## 1. Overall Execution Philosophy (Claude Agentic Standards)

- **Deterministic skeleton + intelligent nodes**: The Planner decides routing, but the graph structure (edges + conditional) is explicit and auditable.
- **Structured everything**: All inter-node communication is via `TelecomCopilotState` (TypedDict + Pydantic). No free-form natural language between agents except the final user-facing response.
- **Reflection as first-class**: The Critic node after the Synthesizer implements self-critique on factuality, directness, citations, TCO presence, and ambiguity — a core pattern for reliable agentic systems.
- **Grounding over cleverness**: Research tools and the Synthesizer are under strict "only verified facts from sources" constraints. The Critic and Evaluation Node police this.
- **Resilience by design**: The chat router has a high-quality deterministic fallback so the user never receives a useless error. The system "always delivers real results."
- **Proactive + Direct UX contract**: From the user's first message, deliver a rich first-pass answer. Ask clarifying questions only when critical information is missing *and* not inferable. No leading questions unless the user explicitly asks for more details.

---

## 2. State Contract (`TelecomCopilotState`)

Defined in `backend/app/agents/state.py`.

Key fields (all optional where appropriate for partial updates):

- **Session**: `session_id`, `turn_count`
- **Conversation**: `messages` (with `add_messages` reducer)
- **Understanding**: `intent` (StructuredIntent), `user_profile` (UserProfile)
- **Retrieval**: `retrieved_context` (list of RetrievedChunk), `tool_results` (dict)
- **Specialist Outputs**: `specialist_outputs` (dict of specialist results)
- **Decisions**: `recommendations` (list of Recommendation), `comparison` (ComparisonTable)
- **Quality & Safety**: `confidence` (float), `safety_flags` (list), `requires_human` (bool)
- **Final**: `final_response` (str), `suggested_actions` (list)
- **Observability**: `trace_id`, `current_agent`

All nodes return a dict of updates to this state. The Critic and Evaluation nodes can read the full draft state before final handoff.

---

## 3. Node-by-Node Execution (with Inputs, Responsibilities, Outputs, Prompts)

### 3.1 Gateway
- **File**: `nodes/gateway.py`
- **Purpose**: Session bootstrap, basic rate limiting, early safety pre-filter.
- **Inputs**: Raw user message + optional persona hint + context.
- **Key Logic**: Mask obvious PII, detect injection patterns, increment rate limit counter in Redis.
- **Outputs**: `session_id`, `turn_count`, initial `safety_flags` if any.
- **Failure Mode**: If rate limited → short-circuit to human escalation message.

### 3.2 Safety Guard
- **File**: `nodes/safety_confidence.py` (safety portion)
- **Purpose**: Input sanitization and output guardrails.
- **Inputs**: Current messages + any early flags.
- **Key Logic**: PII regex masking, keyword-based injection detection, post-processing safety (e.g., soften over-confident guarantees).
- **Outputs**: Updated `safety_flags`, possibly early short-circuit final response.
- **Enterprise Note**: This node (plus the Critic later) is why the system can claim strong safety without being overly restrictive on legitimate queries.

### 3.3 Intent Extraction
- **File**: `nodes/intent.py`
- **Purpose**: Turn natural language into structured `StructuredIntent`.
- **Prompt** (`agents/prompts/intent.md`): Explicitly asks for persona, num_lines, budget_max, primary_usage, current_carrier, current_devices, wants_trade_in, travel_international, location_zip, must_have, nice_to_have, raw_query.
- **Inputs**: Recent conversation history + latest user message.
- **Key Logic**: LLM (structured output via Pydantic parser) + strong heuristic fallback (keyword rules for family, senior, military, budget signals, etc.).
- **Outputs**: Populates `intent` in state.
- **Why it matters**: This is the "understanding" layer that makes personalization and specialist routing accurate.

### 3.4 Planner
- **File**: `nodes/planner.py`
- **Purpose**: Decide the execution plan for this turn.
- **Prompt** (`agents/prompts/planner.md`): Given intent + profile, output ordered/parallel steps for specialists.
- **Logic** (current):
  - Always: Retrieval + Personalization.
  - If `wants_trade_in` or device signals → Device + Offer.
  - If travel or international signals → Coverage.
  - If persona in {Military, FirstResponder, Senior, Student} → Eligibility.
  - Always: Cost Optimization + Recommendation.
  - If multiple lines or strong alternatives → Comparison.
- **Outputs**: Populates `specialist_outputs.plan` (list of steps with reasons).
- **Enterprise Note**: Explicit planning step makes the system auditable and debuggable (visible in LangSmith traces).

### 3.5 Retrieval
- **File**: `nodes/retrieval.py`
- **Purpose**: Gather authoritative context (curated + live).
- **Inputs**: Intent signals (persona, lines, budget, usage, travel, etc.).
- **Key Logic**:
  - Vector + keyword search over seed chunks (with metadata filters).
  - Call `research_current_promos` and `research_trade_in_values` for live data.
  - Merge, dedupe by ID/source, keep top N.
- **Outputs**: `retrieved_context` (list of RetrievedChunk with citations) + `tool_results` (structured plans, devices, etc.).
- **Citations**: Every chunk carries its `source_url`.

### 3.6 Personalization
- **File**: `nodes/specialists.py` (personalization_node)
- **Purpose**: Enrich the user profile for this session.
- **Logic**: Merge intent signals into `user_profile` (persona, family_size, budget_sensitivity, coverage_priority, eligibility list, device_preference, previous_recommendations).
- **Outputs**: Updated `user_profile`.

### 3.7 Specialist Nodes (Device, Offer, Coverage, Eligibility, Cost Optimization)
These can conceptually run in parallel after Personalization.

- **Device** (`device_node`): Calls `get_devices` + `get_trade_ins`. Returns current device catalog + trade values. Can accept "current_device" from intent for upgrade analysis.
- **Offer** (`offer_node`): Calls `get_promotions`. Returns active visible promos (with requirements, stacking, expiration).
- **Coverage** (`coverage_node`): Calls `get_coverage` (ZIP or location aware).
- **Eligibility** (`eligibility_node`): Calls `get_eligibility`. Returns relevant plans/promos for military/55+/student/first-responder signals.
- **Cost Optimization** (`cost_optimization_node`): Calls live research for freshness, then `calculate_simple_tco` for each candidate plan + device scenario. Produces `effective_monthly_after_credits`, `first_year_total`, source notes.

All specialists write into `specialist_outputs.<specialist_name>` and carry citations.

### 3.8 Recommendation
- **File**: `nodes/specialists.py` (recommendation_node)
- **Purpose**: Produce the core ranked recommendation objects.
- **Inputs**: Plans from tool_results + cost data + live research.
- **Outputs**: List of `Recommendation` dicts (id, rank, title, carrier, estimated_monthly, effective_monthly_after_credits, key_benefits, tradeoffs, next_actions, citations, confidence, source_url, as_of, live_research_used).
- **Visible / Active Guard**: Only uses plans with `visible` and `active` true.
- **Proactivity**: Designed to be useful from the very first user message.

### 3.9 Comparison Table
- **File**: `nodes/specialists.py` (comparison_node)
- **Purpose**: Objective multi-option view when the user would benefit from side-by-side.
- **Outputs**: `comparison` with dimensions, rows (including effective monthly), winner_by_dimension, overall_recommendation, citations.
- **Enterprise Note**: Includes TCO dimensions, not just sticker price or "unlimited data."

### 3.10 Synthesizer
- **File**: `nodes/synthesizer.py`
- **Prompt** (`agents/prompts/synthesizer.md` — heavily updated per user standards):
  - Must start with proactive first-pass answer based on the user's opening message.
  - Must include effective monthly after credits when devices/trade-ins are relevant.
  - Must use explicit citations with source + date + link.
  - Must be direct (no leading questions unless the user asked for more details).
  - Must include strong always-on disclaimer with hyperlinks.
  - Visible only as postpaid alternative when budget signals.
  - If no verified data → say so clearly.
- **Inputs**: Full draft state (intent, retrieved_context, specialist_outputs, recommendations, comparison).
- **Outputs**: `final_response` (the text the user sees) + `suggested_actions`.
- **Tone**: Knowledgeable expert friend. Direct, factual, useful. Not salesy or chatty.

### 3.11 Critic (Reflection) — Key Enterprise Addition
- **File**: `nodes/critic.py` (new)
- **Purpose**: Self-critique of the draft response before it reaches the user.
- **Logic** (current implementation):
  - Check that device-related recs have `effective_monthly_after_credits`.
  - Check that recs have `source_url` + `as_of`.
  - Check that final response contains "verify" language + disclaimers.
  - If issues found, append concise critique to `suggested_actions` and optionally append a note to `final_response` for transparency.
- **Why it exists**: Implements the "reflection" pattern from agentic best practices. Makes the system self-improving and catches quality issues (factuality, directness, citation completeness) that a single synthesis pass can miss.
- **Future evolution**: Can be turned into a loop (send critique back to Synthesizer) or used to score responses for offline improvement of prompts/golden dataset.

### 3.12 Evaluation Node
- **File**: `nodes/evaluation_agent.py` (and `app/evaluation/run_ragas.py`)
- **Purpose**: Offline / on-demand quality measurement.
- **Runs**: RAGAS (faithfulness, relevance, context precision/recall) + custom checks (citation presence, effective monthly shown, directness, no non-active plans, research freshness).
- **Inputs**: Golden dataset + actual responses (or traces).
- **Outputs**: Scores + diagnostics. Can be triggered by the `agent-qa` skill or CI.
- **Integration**: The node in the graph is lightweight (can be no-op in normal user paths); the real work lives in the evaluation module and the skill.

### 3.13 Confidence Scorer
- **File**: `nodes/safety_confidence.py`
- **Purpose**: Final quality gate.
- **Logic**: Average confidence from recommendations + safety flags + critic findings. If below threshold or policy requires → set `requires_human = true`.
- **Outputs**: `confidence`, `requires_human`.

### 3.14 Human Handoff
- **Purpose**: Graceful degradation / escalation.
- **Outputs**: A payload containing the full context (intent, retrieved chunks, specialist outputs, critic findings, trace_id) so a human can take over intelligently.

---

## 4. Research & Tool Execution Details (Real-Time Factual Layer)

See `backend/app/tools/telecom_tools.py` for the current implementation.

**research_current_promos(carrier, device_model=None, plan_id=None)**:
1. Free search (DuckDuckGo HTML) for discovery.
2. Direct fetch of known public pages for that carrier.
3. LLM extraction (only if key present) with strict "verified facts only" prompt.
4. Fallback: if no LLM or extraction fails → return [] (caller should not invent).
5. Always return `source_url` + `as_of`.

**research_trade_in_values**:
- Same hybrid pattern.
- Returns typical value + how credits are applied (instant vs monthly) + source.

**calculate_simple_tco**:
- Pure function, no LLM.
- Used by CostOpt specialist and the resilient fallback in the chat router.
- Produces the numbers shown in UI cards as "effective monthly after credits."

**Per-Session Caching**:
- Redis keys like `research:promos:{carrier}:{device}:{plan}` with ~1h TTL.
- Ensures freshness without hammering public sites on every turn of a conversation.

**Factual Contract (enforced by Critic, subagents, and prompts)**:
- Never return non-active or non-visible plans.
- Never invent credit amounts, expiration dates, or "up to" numbers not present in sources.
- If the live page says "see store for exact" → either show the mechanics that *are* stated or note the limitation.

---

## 5. Fallback & Resilience Paths (Why the Product Never Gives Generic Errors)

In `backend/app/api/routers/chat.py`:

```python
try:
    final_state = await run_copilot_graph(initial_state)
except Exception:
    # High-quality deterministic path using tools + TCO + research
    # This is what the user sees instead of "trouble reaching the recommendation engine"
    plans = await get_plans(...)
    for each plan:
        tco = calculate_simple_tco(...)
        live = await research_current_promos(...)
        build rec with effective monthly, source, as_of, citations
    final_state = { "final_response": "...", "recommendations": [...], ... }
```

This is a deliberate enterprise design choice: the user experience contract is "you will always receive useful, grounded recommendations," not "the AI might be unavailable."

The same philosophy applies inside nodes (LLM calls have except → heuristic or seed-based results).

---

## 6. Evaluation & Continuous Improvement Workflow

1. **Golden Dataset** (`evaluation/golden_dataset.json`): Questions + expected intent + grounded plan IDs + notes.
2. **Automated Scoring** (`app/evaluation/run_ragas.py` + custom checks in `agent-qa` skill).
3. **Runtime Signals**: Critic findings + confidence scores + user feedback (stored in Postgres).
4. **Human + Automated Review**:
   - Subagents (`langgraph-agent-reviewer`, `fullstack-qa-reviewer`) for code changes.
   - `/agent-qa` skill for full test + RAGAS + citation + directness run.
5. **Improvement Levers**:
   - Expand golden dataset.
   - Refine prompts (via subagent findings).
   - Improve research parsing / add more sources.
   - Tighten critic rules.
   - Add more reflection loops if critic findings are frequently actionable.

---

## 7. Mermaid Diagrams (Additional Views)

### Detailed Agent Graph with Data Contracts (simplified excerpt)

```mermaid
flowchart TD
    subgraph Understanding
        Intent[Intent Extraction] -->|StructuredIntent| Planner
    end

    subgraph Research
        Retrieval[Retrieval] -->|retrieved_context + tool_results| Specialists
        ResearchTools[Live Research Tools] -->|offers with source+as_of| Specialists
    end

    subgraph Decision
        Specialists --> Recommendation
        Recommendation --> Comparison
        Comparison --> Synthesizer
        Synthesizer --> Critic
        Critic -->|critique findings| Synthesizer
        Critic --> Evaluation
    end

    subgraph Quality
        Evaluation --> Confidence
        Confidence -->|low| Human
        Confidence -->|ok| END
    end

    Planner --> Retrieval
    Planner --> Specialists
```

### Research Flow (Real-Time Factual)

```mermaid
flowchart LR
    Query[User Query + Intent] --> FreeSearch[Free DuckDuckGo Search]
    FreeSearch --> CarrierPages[Direct Fetch of Public Carrier Pages]
    CarrierPages --> Extraction[Strict LLM Extraction<br/>'ONLY verified facts']
    Extraction --> Cache[Per-Session Redis Cache]
    Cache --> Specialists[Specialist Nodes + TCO]
    Seed[Curated Seed<br/>visible/active/last_verified] --> Specialists
    Specialists --> Citations[All outputs carry source_url + as_of]
```

---

## 8. How This Compares to Typical Enterprise Systems

- Most enterprise "AI advisors" are thin wrappers around RAG + one LLM call.
- This system has: explicit planning, multiple specialist agents, reflection (Critic), tool use with fallbacks, hybrid real-time research, mandatory citations on every rec, TCO math, proactive direct UX contract, self-QA via automations, and resilient "never fail the user" behavior.
- The combination of **grounding + reflection + automations + evaluation** is what allows it to claim it "beats enterprises in every parameter."

---

## 9. References & Related Documents

- `docs/ARCHITECTURE.md` — System context, containers, technology decisions.
- `docs/PRD.md` — Product requirements and success metrics.
- `docs/CLAUDE_AUTOMATIONS.md` — Full guide to the .claude/ setup.
- `docs/EVALUATION.md` — RAGAS, golden dataset, and quality metrics in detail.
- `backend/app/agents/graph.py` + `state.py` + individual node files — source of truth for current implementation.
- `.claude/agents/langgraph-agent-reviewer.md` — The living subagent prompt that audits this architecture.

This workflow document, combined with the code and the automations, is what allows the Telecom AI Copilot to be a living, auditable, continuously improving enterprise-grade multi-agent system rather than a static demo.