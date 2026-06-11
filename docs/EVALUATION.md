# Evaluation & Quality Framework — Telecom AI Copilot

**Version**: 1.0 | **Last Updated**: 2026-06-11

This document describes how the system measures and continuously improves recommendation quality (factuality, grounding, directness, TCO accuracy, citation completeness, etc.). It is the operational companion to the `agent-qa` skill and the two subagents.

---

## 1. Philosophy

Enterprise recommendation systems in regulated domains fail when they:
- Hallucinate prices or promos.
- Give ambiguous answers ("see the app/store").
- Hide total cost (plan + device + credits).
- Recommend non-active or non-visible plans.
- Are chatty instead of direct and proactive.

This project treats **evaluation as a first-class, automated, continuous process**, not a one-time checkbox.

Core principles:
- **Only verified facts** from public sources or the curated seed (with `last_verified` + `source_url`).
- **Measurable**: RAGAS + custom metrics that directly map to the user contract (effective monthly after credits, citations with links, direct first-pass, no non-active plans).
- **Self-improving**: Feedback, critic findings, and `agent-qa` + subagent output feed back into prompts, golden dataset, and research logic.
- **Never generic failure**: The resilient fallback path in chat must still produce high-quality grounded results.

---

## 2. Automated Evaluation (RAGAS + Custom)

### 2.1 RAGAS Metrics (Core)
Run via `backend/app/evaluation/run_ragas.py` or the `agent-qa` skill.

- **Faithfulness**: Is the generated answer factually consistent with the retrieved context? (Target: high — this is the "never fabricate" contract.)
- **Answer Relevance**: Does the answer actually address the user's query?
- **Context Precision**: Are the retrieved chunks relevant to the question?
- **Context Recall**: Did we retrieve the chunks that contain the information needed to answer correctly?

### 2.2 Custom / Domain-Specific Metrics (This Project)
These are checked inside `agent-qa` and the subagents:

- **Citation Presence & Quality**: Every recommendation must have `source_url` + `as_of`. The final response must contain links + "verify on carrier site" language.
- **Effective Monthly After Credits**: When the query involves devices or trade-ins, the response must surface `effective_monthly_after_credits` (from `calculate_simple_tco`).
- **Direct First-Pass Behavior**: The response should be useful from the user's opening message. Excessive clarifying questions or leading language are flagged.
- **Visible / Active Plans Only**: No recommendations should reference non-active or non-visible plans from the seed.
- **Research Freshness & Factuality**: Live research results must carry real `source_url` + `as_of` from the fetch. If the tool returned empty because it was uncertain, the response must not invent numbers.
- **TCO Correctness** (spot checks): Device + trade-in math in the seed + TCO tool should be internally consistent with the documented credit mechanics.
- **No Ambiguous "See Store"**: When exact values are not available, the system must either provide the nearest verified mechanics or clearly state the limitation.

### 2.3 Golden Dataset
Location: `evaluation/golden_dataset.json`

Structure (example):
```json
{
  "id": "q001",
  "persona": "Family",
  "question": "Family of 4, heavy Netflix and gaming, two iPhone 14s to trade in, max $210/mo total. Which carrier and plan is best right now?",
  "expected_intent": { "num_lines": 4, "wants_trade_in": true, ... },
  "grounded_in": ["tmobile-experience-beyond", "verizon-unlimited-plus"],
  "notes": "Should surface trade-in credits, streaming bundles, and effective monthly."
}
```

**Current size**: 50+ curated cases covering all major personas and journeys (new customer, family, upgrade/trade, senior, military, traveler, budget, gamer, etc.).

**Target**: 500+ with ongoing expansion from real user feedback and adversarial cases (ambiguous research, budget edge cases, Visible as alternative, etc.).

**How it is used**:
- By the `agent-qa` skill.
- By the `fullstack-qa-reviewer` subagent.
- In CI (recommended) to gate merges that affect retrieval, research, synthesis, or TCO.

---

## 3. Runtime Quality Signals (Critic + Confidence + Feedback)

### 3.1 Critic Node (in-graph reflection)
- Runs after the Synthesizer on every turn.
- Checks: effective monthly present when relevant, source + as_of on recs, disclaimer language in final response, etc.
- Appends findings to `suggested_actions` (and optionally to the final response for transparency).
- These findings are visible in LangSmith traces and can be used offline to improve prompts or the golden dataset.

### 3.2 Confidence Scorer + Human Escalation
- Combines recommendation confidence, safety flags, and critic findings.
- If below threshold or policy requires → `requires_human = true` and the response includes escalation language + full context for a human.
- This is the safety net for the "never be incorrect or ambiguous" rule.

### 3.3 User Feedback Loop
- The UI (and `/feedback` endpoint) collects ratings + free-text comments tied to `trace_id` and recommendation IDs.
- Stored in Postgres (`Feedback` table).
- Can be used to:
  - Identify weak golden cases.
  - Flag prompts that produce low-rated or low-citation output.
  - Expand the golden dataset with real "hard" queries.

---

## 4. Running Evaluation

### 4.1 Via the `agent-qa` Skill (Recommended)
```bash
claude --skill agent-qa
```

This runs the full suite (pytest, RAGAS + customs, graph integrity, research spot checks, frontend checks) and produces a human-readable report with issues + fixes.

### 4.2 Manual / CI
```bash
# Full test + eval
make test
make eval

# Or directly
cd backend
source .venv/bin/activate
PYTHONPATH=. python -m pytest tests/ -q --tb=short
PYTHONPATH=. python -m app.evaluation.run_ragas
```

### 4.3 Graph Integrity (part of agent-qa)
Python snippet that builds the graph and asserts expected nodes and no state key conflicts:
```python
from app.agents.graph import get_graph
g = get_graph()
nodes = list(g.nodes.keys())
assert 'intent_extraction' in nodes and 'comparison_table' in nodes and 'critic' in nodes
```

---

## 5. Metrics Dashboard (Conceptual)

In a mature setup you would expose (via LangSmith + custom logging or a simple internal dashboard):

- RAGAS scores over time (per release or per day).
- Citation coverage % on live recommendations.
- % of responses that included "effective monthly after credits" when devices were relevant.
- Fallback rate (should be near zero).
- Critic finding rate (useful signal for prompt/research improvement).
- User feedback distribution (rating + comments).
- Research freshness (time since last successful live fetch for major carriers).

The `agent-qa` skill + subagents are the current mechanism that makes these visible to humans on every change.

---

## 6. Continuous Improvement Loop

1. **Change** (agent, prompt, research tool, seed, TCO logic, frontend display).
2. **Automated Gate**: Hooks + `agent-qa` skill + subagent reviewers run.
3. **Findings** → Fix (or accept with justification).
4. **Runtime Signals** (Critic + user feedback + RAGAS on real traffic) flow back into the golden dataset or prompt refinements.
5. **Subagent / Skill re-run** on the next iteration.

This is the agentic equivalent of "test-driven + continuous integration" for a complex multi-agent recommendation system.

---

## 7. Adversarial & Edge Case Testing

The golden dataset should (and does) include:
- Budget queries where the user wants the cheapest visible option.
- Queries that would benefit from Visible as a postpaid alternative.
- Ambiguous research scenarios (page says "see store for exact").
- Trade-in + device upgrade math.
- Multi-line family with mixed eligibility (one military, one 55+, students).
- Rural coverage priority vs price.
- First message with very little information (tests proactivity).

The Critic + `agent-qa` checks are explicitly looking for violations of the "show nearest verified or say unsure" rule.

---

## 8. Related Documents & Code

- `evaluation/golden_dataset.json` — The current test cases.
- `backend/app/evaluation/run_ragas.py` — The RAGAS runner.
- `.claude/skills/agent-qa/SKILL.md` — The automated QA workflow (run this).
- `.claude/agents/fullstack-qa-reviewer.md` — The subagent that reviews evaluation coverage.
- `docs/PRD.md` — The user contract that these metrics exist to protect.
- `docs/AGENT_WORKFLOWS.md` — How the Critic and Evaluation Node fit into the runtime graph.
- `backend/app/agents/nodes/critic.py` + `synthesizer.py` — Where runtime quality signals are generated.

---

## 9. Future Enhancements

- Property-based testing for the TCO function and research parsers.
- Automated golden dataset expansion from low-rated or low-citation live sessions.
- A/B framework that measures downstream "decision quality" (time to decision, satisfaction, actual plan chosen vs recommended).
- Stronger integration of evaluation metrics into the Critic (so the graph itself can refuse low-quality drafts).
- Public (anonymized) quality dashboard so users can see the system's measured faithfulness and citation coverage over time.

---

This evaluation framework, combined with the baked-in Claude automations and the Critic reflection node, is a large part of what allows Telecom AI Copilot to claim it operates at a higher quality bar than typical enterprise recommendation agents. Quality is not hoped for — it is measured, enforced, and continuously improved.