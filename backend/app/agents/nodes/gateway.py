"""Gateway Agent node."""
from __future__ import annotations

from typing import Any, Dict

from app.agents.state import TelecomCopilotState
from app.safety.guardrails import detect_injection, mask_pii
from app.memory.redis_client import redis_memory


async def gateway_node(state: TelecomCopilotState) -> Dict[str, Any]:
    session_id = state.get("session_id") or "anon-" + str(hash(str(state.get("messages", []))) % 100000)

    # Rate limit (very simple per session for demo)
    count = await redis_memory.incr_rate_limit(f"session:{session_id}", 60)
    if count > 80:
        return {
            "session_id": session_id,
            "safety_flags": ["rate_limited"],
            "requires_human": True,
            "final_response": "You've reached the rate limit for this session. Please try again later or contact support.",
            "current_agent": "Gateway",
        }

    last_msg = ""
    if state.get("messages"):
        last_msg = state["messages"][-1].get("content", "") if isinstance(state["messages"][-1], dict) else str(state["messages"][-1])

    masked = mask_pii(last_msg)
    is_injection, hits = detect_injection(masked)

    flags = []
    if is_injection:
        flags.append("injection_detected")

    return {
        "session_id": session_id,
        "turn_count": state.get("turn_count", 0) + 1,
        "safety_flags": flags,
        "current_agent": "Gateway",
    }
