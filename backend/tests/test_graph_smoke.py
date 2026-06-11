"""Smoke test the full LangGraph multi-agent system."""
import asyncio
import pytest

from app.agents.graph import run_copilot_graph


@pytest.mark.asyncio
async def test_full_graph_runs_without_crash():
    state = {
        "session_id": "test-smoke-001",
        "messages": [{"role": "user", "content": "Family of 4, two iPhone 14s to trade, max $200/mo, heavy streaming."}],
        "user_profile": {},
        "intent": None,
        "retrieved_context": [],
        "tool_results": {},
        "specialist_outputs": {},
        "recommendations": [],
        "comparison": None,
        "confidence": 0.0,
        "safety_flags": [],
        "requires_human": False,
        "final_response": None,
        "trace_id": "smoke-test",
    }

    final_state = await run_copilot_graph(state)

    assert "final_response" in final_state
    assert isinstance(final_state.get("recommendations", []), list)
    assert final_state.get("confidence", 0) > 0.4 or final_state.get("requires_human") is True
    # At least one agent should have run
    assert final_state.get("current_agent") is not None or final_state.get("final_response")
