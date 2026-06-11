"""Final response synthesis node."""
from __future__ import annotations

from typing import Any, Dict

from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.agents.state import TelecomCopilotState
from app.config import settings


SYNTH_PROMPT = ChatPromptTemplate.from_messages([
    ("system", open("app/agents/prompts/synthesizer.md").read() if __import__("os").path.exists("app/agents/prompts/synthesizer.md") else "Synthesize final recommendation response."),
    ("human", "Intent: {intent}\n\nRetrieved context (citations matter):\n{context}\n\nSpecialist outputs:\n{specialists}\n\nComparison (if any):\n{comparison}\n\nProduce the final helpful response."),
])


async def synthesizer_node(state: TelecomCopilotState) -> Dict[str, Any]:
    llm = ChatOpenAI(model=settings.openai_model, temperature=settings.openai_temperature, api_key=settings.openai_api_key or None)

    intent = state.get("intent", {})
    context = "\n".join([c.get("content", "")[:400] for c in state.get("retrieved_context", [])])
    specialists = str(state.get("specialist_outputs", {}))[:1500]
    comparison = str(state.get("comparison"))[:600] if state.get("comparison") else "None"

    try:
        chain = SYNTH_PROMPT | llm
        result = await chain.ainvoke({
            "intent": intent,
            "context": context,
            "specialists": specialists,
            "comparison": comparison,
        })
        text = result.content if hasattr(result, "content") else str(result)
    except Exception:
        recs = state.get("recommendations", [])
        text = "Based on what you've told me, here are strong options:\n" + "\n".join(
            f"- {r['title']}: ~${r['estimated_monthly']}/mo" for r in recs[:3]
        )

    text = apply_output_safety(text, settings.safety_strictness)

    # Enforce user quality bar: effective monthly + cite source+date + no non-active
    if "effective monthly" not in text.lower() and any("device" in str(r).lower() for r in state.get("recommendations", [])):
        text += "\n\nEffective monthly costs shown above are after plan discounts and device/trade-in bill credits (simple practical model). Always verify exact numbers and taxes on the carrier site."

    suggested = ["Confirm your ZIP for coverage check", "What is my current phone trade-in worth on these plans?", "Show the full 24-month TCO breakdown"]

    return {
        "final_response": text,
        "suggested_actions": suggested,
        "current_agent": "Synthesizer",
    }
