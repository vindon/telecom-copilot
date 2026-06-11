# Subagents for Telecom AI Copilot

These subagents implement the claude-automation-recommender recommendations for specialized, parallel review of the high-quality multi-agent system.

- **langgraph-agent-reviewer.md**: Audits the 17-agent LangGraph (state, graph, nodes, prompts, tools, research, TCO, synthesizer for factuality/directness/citations). Catches issues like node/state key conflicts, weak grounding.
- **fullstack-qa-reviewer.md**: End-to-end QA across backend tests/eval, frontend UI/flows, integration, dev setup, compliance with enterprise standards (proactive, factual, cited, no ambiguity, real results always).

**Usage (Claude Code):**
- Spawn in parallel: "Use langgraph-agent-reviewer and fullstack-qa-reviewer on the changes to backend/app/agents/ and frontend/components/"
- They read code, run checks via tools/Bash, output actionable reports with fixes.
- Combine with /agent-qa skill for full automated test + RAGAS + citation verification.

This setup makes the project self-auditing and continuously improving, beating typical enterprise agent systems on reliability, transparency, and dev velocity. Add more (e.g., security-reviewer for PII/safety nodes) as needed.

See also .claude/skills/agent-qa/SKILL.md and settings.json for hooks.
