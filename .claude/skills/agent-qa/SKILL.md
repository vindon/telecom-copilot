---
name: agent-qa
description: Comprehensive QA for the multi-agent Telecom AI Copilot. Runs pytest smoke/graph/tools, vitest, RAGAS on golden dataset, checks for state key conflicts, factual citations, effective monthly TCO, direct responses, no non-active plans, research freshness. Outputs issues + suggested fixes. Use after any agent/graph/prompt changes.
---

# agent-qa

Enterprise-grade automated QA for the LangGraph 17-agent system, research tools, TCO, grounding, and UI flows. Prevents regressions like node/state conflicts, hallucinated prices, or ambiguous output.

## Invocation
- Claude-only for background analysis (use `context: fork` for long runs).
- Or user: `/agent-qa "focus on research and TCO"`

## What it runs (embedded logic)
1. Backend: `cd backend && source .venv/bin/activate && PYTHONPATH=. pytest tests/ -q --tb=short -k "graph or tool or smoke"`
2. Evaluation: `python -m app.evaluation.run_ragas` (or manual on golden_dataset.json for faithfulness, context recall, citation presence, "effective monthly" in responses, "only verified facts").
3. Graph integrity: Python snippet to `from app.agents.graph import get_graph; g=get_graph(); print('Nodes:', list(g.nodes.keys()))` – assert no conflicts (e.g., no "intent" node vs state key).
4. Research freshness: Call tools with real queries, verify citations have source_url + as_of, no assumptions.
5. Frontend (if running): Compile check + vitest.
6. Manual spot checks on chat responses for: first-pass direct answer, no leading questions unless asked, Visible only as alternative, strong disclaimers with links.

## Output format
- List of issues (e.g., "Graph build would fail on X", "Research returned ambiguous data for Y", "Missing effective monthly in rec Z", "RAGAS faithfulness < 0.9").
- Suggested fixes (code diffs or prompts).
- Overall score (e.g., "Enterprise readiness: 92/100 – beats competitors on grounding & explainability").
- Recommendations for next (e.g., "Add more golden questions for Visible plans").

Run this skill after every agent edit, research tool change, or before demos. Combined with the langgraph-agent-reviewer subagent for parallel deep review, this makes the system self-improving and higher quality than typical enterprise copilots (which often lack rigorous RAGAS + citation enforcement + real-time factual research).

See also the dev-env-setup skill for prerequisites.
