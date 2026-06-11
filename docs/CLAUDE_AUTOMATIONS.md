# Claude Code Automations — Telecom AI Copilot

**Version**: 1.0 | **Last Updated**: 2026-06-11

This document explains the complete `.claude/` setup that was incorporated from the claude-automation-recommender analysis. These automations are a first-class part of the project and are a major reason the system can claim "enterprise-beating" development velocity and quality.

---

## 1. Why These Automations Exist

The original "grok build nightmares" complaint (manual venv wrestling, Python version hell, missing deps causing 500s, graph state key conflicts slipping through, no repeatable QA for the complex 17-agent system, etc.) is exactly what the recommender skill was designed to solve.

By baking the recommendations directly into the repo as `.claude/` configuration + skills + subagents, the project becomes **self-auditing and self-improving** — a core Claude Agentic SDK pattern.

**What this delivers**:
- Local development is reliable and fast (no Docker required for daily work).
- Code quality (lint, format, tests) is enforced on every edit.
- The complex multi-agent core (graph, state, research tools, prompts, TCO, citations, direct responses) gets specialized parallel review.
- Evaluation (RAGAS, factual grounding, "effective monthly after credits", no non-active plans) is automated and repeatable.
- The same automations that make development better also help maintain the "enterprise-beating" qualities of the running product.

---

## 2. Directory Structure

```
.claude/
├── settings.json                 # Hooks (PostToolUse / PreToolUse)
├── mcp.json                      # Recommended MCP servers (context7 + Playwright)
├── skills/
│   ├── dev-env-setup/
│   │   └── SKILL.md              # One-command local setup (user-only)
│   └── agent-qa/
│       └── SKILL.md              # Full automated QA (RAGAS + graph + citations + TCO + directness)
└── agents/
    ├── README.md
    ├── langgraph-agent-reviewer.md   # Specialized reviewer for the 17+ agent system
    └── fullstack-qa-reviewer.md      # End-to-end reviewer (tests, UI, eval, devex)
```

---

## 3. Hooks (`.claude/settings.json`)

**PostToolUse** (automatic quality gates on edit):
- For `backend/**/*.{py}`: Run `ruff check --fix`, `black`, and related pytest (graph/tool smoke).
- For `frontend/**/*.{ts,tsx}`: Run `eslint --fix`, `prettier --write`, and related vitest.

**PreToolUse** (protections):
- Block direct edits to `.env*` (warns about breaking services/LLM keys).
- Block edits to lockfiles (should be managed by package managers).
- Block edits to critical agent core files (`backend/app/agents/{prompts,state,graph}.*`) without explicit confirmation (these control the factual, safe, direct behavior of the copilot).

These hooks were chosen because the codebase has:
- Strong Python linting/formatting (ruff + black + isort + mypy in pyproject.toml).
- Frontend linting (eslint + prettier).
- A complex agent core that must not regress on grounding or state hygiene.
- Sensitive environment and data files.

**How to use**: Once you have Claude Code / Cursor / compatible client configured with this repo, the hooks run automatically on relevant file operations.

---

## 4. Skills

### 4.1 dev-env-setup (User-only)

**Location**: `.claude/skills/dev-env-setup/SKILL.md`

**Purpose**: Eliminates the "grok build nightmares" of manual Python version, venv, Postgres/Redis, npm peer-dep flags, .env validation, and port conflicts.

**Invocation**: User-only (`disable-model-invocation: true`) because it has side effects (starting services, modifying local environment).

**What it does** (high level — see the SKILL.md for the full embedded script):
- Ensures Python 3.12 (the version the pinned deps were validated against).
- Creates `backend/.venv` and installs requirements (with PYO3 compat flag).
- Starts `postgresql@16` and `redis` via brew services (or guides equivalent).
- Creates the `telecom` user + `telecom_copilot` database (idempotent).
- Runs `npm install --legacy-peer-deps` in frontend (React 19 RC + Next 15 reality).
- Validates .env and prints the exact launch commands for backend and frontend.
- Verifies imports and DB/Redis connectivity.

**Why it is enterprise-grade**: Reproducible local environments are a prerequisite for reliable CI, contributor onboarding, and "it works on my machine" elimination. This skill + the no-Docker path is the recommended daily development experience.

### 4.2 agent-qa (Claude-only or Both)

**Location**: `.claude/skills/agent-qa/SKILL.md`

**Purpose**: Automated, comprehensive quality assurance for the multi-agent system. This is the primary way the project stays "enterprise-beating" over time.

**What it runs** (see SKILL.md for exact commands):
- Backend pytest (graph smoke, tool tests, state integrity).
- RAGAS + custom checks against `evaluation/golden_dataset.json` (faithfulness, context recall, citation presence, "effective monthly after credits" present, direct first-pass behavior, no non-active plans, research freshness).
- Graph build verification (no state key conflicts, expected nodes including "critic").
- Research tool spot-checks (real queries, verify citations have source + as_of).
- Frontend compile / type / vitest checks.
- Manual-style review of chat response properties (first-pass, citations, disclaimers, Visible conditional, etc.).

**Output**: List of issues with file:line or test name, suggested fixes, and an overall "enterprise readiness" score.

**Invocation**:
- Recommended: User runs `/agent-qa` before demos, releases, or after significant agent/prompt/research changes.
- Claude can also invoke it (with `context: fork` for long-running eval).

**Why it is critical**: The 17+ agent system, real-time research, TCO math, and "factual only + direct + cited" contract are complex. Manual QA is insufficient. This skill + the subagents below make quality repeatable and visible.

---

## 5. Subagents (`.claude/agents/`)

These are specialized, parallelizable reviewers that implement the "subagent" recommendation from the claude-automation-recommender.

### 5.1 langgraph-agent-reviewer

**File**: `.claude/agents/langgraph-agent-reviewer.md`

**Focus**: The core multi-agent architecture.
- State hygiene (no node name collisions with `TelecomCopilotState` keys — this is what caught and prevented the "intent" / "comparison" / "confidence" bugs).
- Graph structure and routing (deterministic + critic reflection).
- Individual node responsibilities (intent_extraction, specialists, synthesizer, critic, safety, etc.).
- Prompt fidelity (do the prompts in `agents/prompts/` still enforce first-pass, direct, factual, cited, Visible-conditional behavior?).
- Tool robustness (research tools, TCO, fallbacks).
- Integration with evaluation and safety layers.

**When to spawn**: After any change to `backend/app/agents/`, `graph.py`, `state.py`, `tools/telecom_tools.py`, or the prompt markdown files. Run it in parallel with the fullstack reviewer.

### 5.2 fullstack-qa-reviewer

**File**: `.claude/agents/fullstack-qa-reviewer.md`

**Focus**: Everything outside the pure agent graph.
- Tests & evaluation (pytest, vitest, RAGAS/golden, coverage of research fallbacks, TCO, citation checks).
- Frontend (chat streaming correctness, recommendation cards, comparison tables, disclaimers, onboarding flows, no TS/build regressions).
- Integration (chat router resilience, memory persistence, frontend ↔ backend contract).
- DevEx & ops (does the dev-env-setup skill still work? Are hooks firing? Is CI green?).
- Compliance with the "always real results + factual + direct" user contract.

**When to spawn**: On any change touching tests/, evaluation/, frontend/, chat router, or dev setup files. Pair with the langgraph reviewer for complete coverage.

**Usage Pattern (Claude Code)**:
```
Use langgraph-agent-reviewer and fullstack-qa-reviewer in parallel on the diff for backend/app/agents/ and frontend/components/chat/.
```

They read code, can run Bash for tests/builds, and return structured reports with file:line + fixes. This is the "parallel specialized reviewers" pattern that makes large agentic codebases manageable.

---

## 6. MCP Servers (`.claude/mcp.json` example)

```json
{
  "mcpServers": {
    "context7": {
      "command": "npx",
      "args": ["-y", "@context7/mcp-server"],
      "description": "Live documentation for Next.js 15, React, LangChain/LangGraph, FastAPI, Pydantic — essential for the agentic research, graph, and UI without hallucinations."
    },
    "playwright": {
      "command": "npx",
      "args": ["-y", "@playwright/mcp"],
      "description": "Browser automation for E2E QA of the chat UI, onboarding, recommendation cards, and real-time research results. Complements vitest."
    }
  }
}
```

**How to use**:
- Add these (or the ones you prefer) to your Claude Code MCP configuration.
- `context7` is especially valuable for this codebase because the agent logic, research tools, and Next.js UI rely on deep knowledge of rapidly evolving libraries.
- `playwright` lets you automate real user flows ("family of 4 trading phones → chat → verify effective monthly and citations appear correctly") as part of the `fullstack-qa-reviewer` or `agent-qa` workflows.

---

## 7. Plugins

The project benefits from (and recommends):
- `anthropic-agent-skills` (or equivalent core bundle) for general productivity.
- `frontend-design` plugin for the custom Next.js / Tailwind / shadcn-inspired components (recommendation cards, streaming chat, TCO displays, disclaimers).

These are referenced in the recommender output and in the main README.

---

## 8. How the Automations Work Together (Example Workflow)

1. Developer makes a change to a specialist node or research tool.
2. **Hooks** automatically run ruff/black/eslint + relevant tests on save.
3. Developer (or Claude) runs `claude --skill agent-qa` → gets RAGAS scores, graph integrity, citation/factual checks, and a list of issues.
4. In parallel, Claude is asked to "use langgraph-agent-reviewer and fullstack-qa-reviewer on the changes."
5. Subagents return detailed reports with file:line + suggested fixes.
6. Fixes are applied (often by Claude using the reports).
7. Hooks re-validate on the next edits.
8. If the change affects local setup, the `dev-env-setup` skill is the documented way for anyone (teammate, future self) to get back to a working state.

This loop is what makes the system "self-improving" at the code + agent + evaluation level — far beyond what most enterprise AI projects achieve with manual processes.

---

## 9. Adding or Evolving Automations

- New common pain point? Add a hook or skill.
- New specialized review need (e.g., "compliance-reviewer" for eligibility logic)? Add a subagent.
- Want more MCP power (real DB access during dev, advanced browser flows)? Extend `.claude/mcp.json`.
- The structure is intentionally simple (JSON + Markdown + embedded scripts) so it is easy to maintain alongside the product.

All new automations should be documented here and referenced from the main README and `docs/CONTRIBUTING.md`.

---

## 10. Relation to the Rest of the Documentation

- `docs/ARCHITECTURE.md` and `docs/AGENT_WORKFLOWS.md` describe the *runtime* multi-agent system.
- This document + the files in `.claude/` describe the *development and quality* system that keeps the runtime system healthy.
- `docs/PRD.md` defines the user-facing product requirements that the automations ultimately protect (factual grounding, direct responses, TCO, citations, never generic errors, etc.).
- `docs/CONTRIBUTING.md` tells humans how to work with both layers.

Together they form a complete, production-grade reference implementation of a high-quality, self-improving multi-agent recommendation platform.

---

**Summary**: The `.claude/` setup is not "nice to have" documentation — it is executable infrastructure that directly addresses the original pain points and enforces the enterprise-beating qualities (grounding, reliability, explainability, self-audit) at development time. Treat it as part of the core product.