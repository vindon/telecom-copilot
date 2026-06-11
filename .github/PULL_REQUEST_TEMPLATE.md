## Description
Please include a summary of the change and which issue is fixed. Please also include relevant motivation and context.

Fixes # (issue)

## Type of change
Please delete options that are not relevant.

- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update
- [ ] Refactoring / code quality
- [ ] Performance improvement
- [ ] Other (please describe):

## How Has This Been Tested?

Please describe the tests that you ran to verify your changes. Provide instructions so we can reproduce.

- [ ] I ran `claude --skill agent-qa` (or equivalent manual QA) and addressed findings
- [ ] I spawned `langgraph-agent-reviewer` and/or `fullstack-qa-reviewer` subagents on the changes (when touching agents, prompts, research, graph, or evaluation)
- [ ] I ran `make test` / `pytest` + `vitest`
- [ ] I verified the graph builds cleanly (`PYTHONPATH=backend python -c "from app.agents.graph import get_graph; get_graph()"` or via the skill)
- [ ] I tested the chat flow with realistic queries and confirmed real results + citations + effective monthly (no generic errors)
- [ ] Frontend builds and typechecks cleanly (`cd frontend && npm run build && npx tsc --noEmit`)
- [ ] I followed the rules in `docs/CONTRIBUTING.md`

**Test Configuration**:
- Local no-Docker setup via dev-env-setup skill? Yes / No
- Real OPENAI/ANTHROPIC key or placeholder?
- Any specific persona/journey tested?

## Checklist

- [ ] My code follows the style guidelines of this project (hooks will help enforce this)
- [ ] I have performed a self-review of my own code
- [ ] I have commented my code, particularly in hard-to-understand areas
- [ ] I have made corresponding changes to the documentation (README, PRD, ARCHITECTURE, AGENT_WORKFLOWS, CLAUDE_AUTOMATIONS, etc. as appropriate)
- [ ] My changes generate no new warnings
- [ ] I have added tests that prove my fix is effective or that my feature works
- [ ] New and existing unit tests pass locally with my changes
- [ ] Any dependent changes have been merged and published

## Screenshots (if applicable)

## Additional Notes
Any other information that reviewers should know (especially anything that affects factual grounding, citations, TCO display, direct/proactive behavior, or the self-improving automations).
