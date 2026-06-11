"""Evaluation Agent (primarily used offline / in CI).

This node can be called on traces after the fact to score them.
"""
from __future__ import annotations

from typing import Any, Dict

from app.agents.state import TelecomCopilotState


async def evaluation_node(state: TelecomCopilotState) -> Dict[str, Any]:
    # In a real trace this would call RAGAS on the just-completed turn.
    # For the live graph we simply record that evaluation was considered.
    return {
        "current_agent": "Evaluation",
        "specialist_outputs": {
            **state.get("specialist_outputs", {}),
            "evaluation": {"status": "deferred_to_offline_ragas", "trace_id": state.get("trace_id")},
        },
    }
