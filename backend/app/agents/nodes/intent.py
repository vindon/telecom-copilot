"""Intent Agent node — uses LLM with structured output when possible."""
from __future__ import annotations

from typing import Any, Dict

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from app.agents.state import TelecomCopilotState
from app.config import settings
from app.schemas.common import StructuredIntent


INTENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", open("app/agents/prompts/intent.md").read() if __import__("os").path.exists("app/agents/prompts/intent.md") else "Extract StructuredIntent as JSON."),
    ("human", "Conversation so far:\n{history}\n\nLatest message: {message}"),
])

parser = PydanticOutputParser(pydantic_object=StructuredIntent)


async def intent_node(state: TelecomCopilotState) -> Dict[str, Any]:
    messages = state.get("messages", [])
    history = "\n".join([f"{m.get('role', 'user')}: {m.get('content', '')}" for m in messages[-6:]])
    latest = messages[-1].get("content", "") if messages else ""

    llm = ChatOpenAI(model=settings.openai_model, temperature=0.1, api_key=settings.openai_api_key or None)

    try:
        chain = INTENT_PROMPT | llm | parser
        intent: StructuredIntent = await chain.ainvoke({"history": history, "message": latest})
    except Exception:
        # Fallback heuristic
        intent = StructuredIntent(raw_query=latest)
        low = latest.lower()
        if "family" in low or "lines" in low:
            intent.persona = "Family"
        if "senior" in low or "55" in low or "retire" in low:
            intent.persona = "Senior"
        if "military" in low:
            intent.persona = "Military"
        if "travel" in low or "international" in low:
            intent.travel_international = True
        if any(x in low for x in ["4 line", "four line", "family of 4"]):
            intent.num_lines = 4

    return {
        "intent": intent.model_dump(),
        "current_agent": "Intent",
    }
