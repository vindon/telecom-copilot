"""Planner Agent node."""
from __future__ import annotations

from typing import Any, Dict, List

from app.agents.state import TelecomCopilotState


async def planner_node(state: TelecomCopilotState) -> Dict[str, Any]:
    intent = state.get("intent") or {}
    plan_steps: List[Dict[str, Any]] = [
        {"agent": "Retrieval", "reason": "Always ground in current plans, devices, promos"},
        {"agent": "Personalization", "reason": "Apply persona and constraints"},
    ]

    if intent.get("wants_trade_in"):
        plan_steps.append({"agent": "Device", "reason": "Trade-in evaluation required"})
        plan_steps.append({"agent": "Offer", "parallel": True, "reason": "Trade-in promos"})

    if intent.get("travel_international"):
        plan_steps.append({"agent": "Coverage", "reason": "International roaming needs"})

    if intent.get("persona") in ["Senior", "Military", "FirstResponder", "Student"]:
        plan_steps.append({"agent": "Eligibility", "parallel": True})

    plan_steps.append({"agent": "Recommendation", "reason": "Core synthesis"})
    plan_steps.append({"agent": "CostOptimization", "reason": "Show true monthly + 12mo cost"})

    if (intent.get("num_lines") or 1) >= 2:
        plan_steps.append({"agent": "Comparison", "reason": "Multi-line users benefit from explicit tradeoffs"})

    return {
        "specialist_outputs": {"plan": plan_steps},
        "current_agent": "Planner",
    }
