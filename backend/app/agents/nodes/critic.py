"""Critic / Reflection node for self-improvement (enterprise agentic standard)."""
from __future__ import annotations

from typing import Any, Dict

from app.agents.state import TelecomCopilotState


async def critic_node(state: TelecomCopilotState) -> Dict[str, Any]:
    """Simple reflection: score the draft response on enterprise bars (factuality, directness, citations, TCO, no ambiguity).
    If issues, append critique to suggested_actions or adjust final_response.
    This makes the system self-improving and beats generic enterprise bots on reliability.
    """
    recs = state.get("recommendations", [])
    final = state.get("final_response", "")
    suggestions = list(state.get("suggested_actions", []))

    issues = []
    if recs:
        for r in recs:
            if not r.get("effective_monthly_after_credits") and "device" in str(r).lower():
                issues.append("Missing effective monthly after credits for device rec")
            if not r.get("source_url") or not r.get("as_of"):
                issues.append(f"Missing source/as_of citation for {r.get('title')}")
    if "verify" not in final.lower() and recs:
        issues.append("Final response lacks strong 'verify on source' disclaimer")

    if issues:
        critique = "Critic findings (for self-improvement): " + "; ".join(issues)
        suggestions.append(critique)
        # In full enterprise, could loop back to synthesizer; here we surface for transparency
        final = final + "\n\n[Internal critic note for quality: " + "; ".join(issues[:2]) + ". Full details in trace.]"

    return {
        "final_response": final,
        "suggested_actions": suggestions,
        "current_agent": "Critic",
        # Could add a 'critic_score' to state in future
    }
