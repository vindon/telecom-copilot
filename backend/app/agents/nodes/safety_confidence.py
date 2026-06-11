"""Safety + Confidence + Human Escalation nodes."""
from __future__ import annotations

from typing import Any, Dict

from app.agents.state import TelecomCopilotState
from app.safety.guardrails import apply_output_safety, should_escalate_to_human


async def safety_node(state: TelecomCopilotState) -> Dict[str, Any]:
    flags = state.get("safety_flags", [])
    if "injection_detected" in flags:
        return {
            "final_response": "I'm sorry, I can't process that request. Let's keep the conversation focused on telecom recommendations.",
            "requires_human": True,
            "current_agent": "Safety",
        }
    return {"current_agent": "Safety"}


async def confidence_node(state: TelecomCopilotState) -> Dict[str, Any]:
    recs = state.get("recommendations", [])
    avg_conf = sum(r.get("confidence", 0.7) for r in recs) / max(len(recs), 1) if recs else 0.6
    flags = state.get("safety_flags", [])
    escalate = should_escalate_to_human(avg_conf, flags)
    return {
        "confidence": round(avg_conf, 2),
        "requires_human": escalate,
        "current_agent": "Confidence",
    }


async def human_escalation_node(state: TelecomCopilotState) -> Dict[str, Any]:
    return {
        "final_response": state.get("final_response") or
        "I'd like to connect you with a human specialist who can review your specific situation (rural coverage, complex trade-ins, or eligibility). Would you like me to prepare a summary for them?",
        "suggested_actions": ["Speak to specialist", "Try different criteria"],
        "current_agent": "HumanEscalation",
    }
