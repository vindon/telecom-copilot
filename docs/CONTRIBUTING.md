# Contributing to Telecom AI Copilot

Thank you for helping make this the highest-quality, most factual, and most maintainable multi-agent recommendation system possible.

This project ships with **first-class Claude Code automations** (`.claude/`). Using them is not optional for contributors — they are how we keep the "enterprise-beating" bar (factual grounding, direct responses, no generic errors, self-improvement) from regressing.

---

## 1. Development Principles

1. **Factual Grounding is Non-Negotiable**
   - Never fabricate prices, promos, trade-in values, or credit mechanics.
   - Only visible/active plans from public sources or the curated seed (with `last_verified`, `source_url`, `active`/`visible` flags).
   - If uncertain → show nearest verified info or clearly state the limitation. Never be ambiguous.

2. **Direct + Proactive UX**
   - Deliver a rich first-pass answer from the user's opening message.
   - Effective monthly after credits (when devices/trade-ins involved) must be shown.
   - Citations (source + date + link) on every recommendation.
   - Strong disclaimers with hyperlinks.
   - No leading questions unless the user explicitly asks for more details.

3. **Self-Improving via Automations**
   - Hooks catch lint/format/test issues on edit.
   - Use `/dev-env-setup` for reliable local environments.
   - Use `/agent-qa` + the subagents (`langgraph-agent-reviewer` + `fullstack-qa-reviewer`) before opening PRs that touch agents, research, prompts, evaluation, or critical flows.
   - The Critic node + RAGAS + golden dataset are the runtime equivalent of these development automations.

4. **Resilience**
   - The chat endpoint must never return a useless "try again later" error. The resilient fallback (tools + TCO + research) is a first-class feature.
   - Graph builds must stay clean (no node/state key conflicts).

---

## 2. Local Development (No Docker)

**Preferred path**: Use the baked-in skill.

```bash
cp .env.example .env   # Put a real OPENAI_API_KEY (or Anthropic) for full LLM behavior
claude --skill dev-env-setup
```

This gives you a working Python 3.12 venv, services, frontend with the React RC workaround, DB, and exact launch commands.

**Manual path**: See `docs/QUICKSTART.md` or the embedded script inside `.claude/skills/dev-env-setup/SKILL.md`.

**Verify before coding**:
- Backend healthy: `curl http://localhost:8000/health`
- Graph builds cleanly (the `agent-qa` skill or the python snippet in the skill will check this).
- Frontend compiles: `cd frontend && npx tsc --noEmit`

---

## 3. Making Changes

### 3.1 Small / Non-Agent Changes
- Edit → hooks should auto-lint/format + run related tests.
- Run the relevant part of `/agent-qa` if you're touching tests, evaluation, or UI flows that affect recommendation display.
- Commit with clear messages. PR description should note any user-visible behavior change (especially around citations, TCO, directness, or "always real results").

### 3.2 Agent / Graph / Prompt / Research / TCO Changes (High Risk)
These are the parts that directly implement the "factual, direct, cited, enterprise-beating" contract.

**Mandatory before opening a PR**:
1. Run `claude --skill agent-qa` (or the manual equivalent) and address findings.
2. Spawn the subagents in parallel:
   ```
   Use langgraph-agent-reviewer and fullstack-qa-reviewer on the changes to backend/app/agents/ (and any related frontend or test changes).
   ```
3. Fix all P0/P1 issues they report (state hygiene, prompt fidelity, citation enforcement, research factuality, test coverage, UI display of effective monthly + sources, etc.).
4. Re-run `agent-qa` to confirm.

**Why**: These areas have historically caused the exact "nightmares" (graph build crashes, missing citations, ambiguous research output, UI not showing TCO, etc.). The subagents + skill are the mechanism that prevents recurrence.

### 3.3 Adding or Changing Claude Automations Themselves
- Update the relevant file in `.claude/`.
- Update this CONTRIBUTING.md and `docs/CLAUDE_AUTOMATIONS.md` if behavior or recommended usage changes.
- Run `agent-qa` (the skill now depends on the automations working).
- Consider whether the change should be reflected in the main README or architecture docs.

---

## 4. Testing Expectations

- **Unit / Integration**: `make test` (or `pytest` + `vitest`) must be green for the areas you touched.
- **Graph Integrity**: The smoke test + the check inside `agent-qa` must pass (no state key conflicts, expected nodes including "critic", etc.).
- **Factual / Citation / Directness**: The custom checks inside `agent-qa` (and the subagents) must pass. New golden dataset cases are welcome and often required for non-trivial agent changes.
- **RAGAS / Evaluation**: Run the evaluation pipeline (via the skill or `make eval`) on changes that affect retrieval, research, or synthesis. Significant regressions should be investigated before merge.
- **Frontend**: Typecheck + build should be clean. If you change recommendation display or streaming, manually verify (or add a quick Playwright flow if the MCP is configured) that cards show effective monthly, sources as links, and disclaimers.

**Golden Rule**: If your change could cause the user to see a non-cited price, a non-active plan, an ambiguous "see the carrier site" without facts, or a generic error — it needs extra scrutiny via the automations.

---

## 5. Commit & PR Guidelines

- Use clear, conventional commit messages.
- PR title/description should answer: "What user-visible behavior changed?" and "How was it verified with the automations?"
- Link any related golden dataset updates or new test cases.
- If the change touches the Critic, research tools, or the resilient fallback path in `chat.py`, call it out explicitly — these are part of the "never fail the user with ambiguity" contract.
- Request review from someone familiar with the agent core when changing graph.py, state.py, nodes/, prompts/, or research tools.

---

## 6. Release & Deployment

- Production deploys should only happen after a clean `agent-qa` run + subagent reviews on the release candidate.
- The CI (`.github/workflows/`) is a starting point — in a real team you would wire the `agent-qa` skill or equivalent quality gates into the pipeline (fail the build on critical findings or RAGAS regression).
- Image tags should be immutable. Roll back by deploying a previous known-good tag.

---

## 7. Getting Help

- **Stuck on local setup?** Run `/dev-env-setup` or read the embedded script.
- **Agent / research / grounding question?** Spawn the `langgraph-agent-reviewer` (or just ask in the PR).
- **Unclear on expected behavior?** Re-read `docs/PRD.md` (user contract), `docs/AGENT_WORKFLOWS.md` (node responsibilities), and the synthesizer/critic prompts.
- **Want to add a new automation?** Follow the patterns in the existing `.claude/` files and update the relevant docs.

---

## 8. Code of Conduct & Licensing

Be respectful. This project aims to be the reference implementation for high-quality, factual, self-improving multi-agent recommendation systems in regulated domains. Contributions that weaken grounding, citations, directness, or the self-auditing automations will be held to a high bar.

See the root LICENSE and the acknowledgments in the main README.

---

**Thank you.** Every time you use the hooks, run a skill, or spawn a subagent instead of doing manual spot-checks, you are helping keep this system at the level where it genuinely beats typical enterprise copilots on trust, accuracy, and long-term maintainability.