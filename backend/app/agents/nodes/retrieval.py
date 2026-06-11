"""Retrieval Agent — uses tools + vector store."""
from __future__ import annotations

from typing import Any, Dict, List

from app.agents.state import TelecomCopilotState
from app.tools.telecom_tools import retrieve_ground_truth, get_plans
from app.rag.vector_store import get_vector_store


async def retrieval_node(state: TelecomCopilotState) -> Dict[str, Any]:
    intent = state.get("intent") or {}
    query_parts = []
    if intent.get("persona"):
        query_parts.append(intent["persona"])
    if intent.get("primary_usage"):
        query_parts.extend(intent["primary_usage"])
    if intent.get("num_lines"):
        query_parts.append(f"{intent['num_lines']} lines")
    query = " ".join(query_parts) or (state.get("messages", [{}])[-1] or {}).get("content", "best family plans 2026")

    store = get_vector_store()
    try:
        vector_hits = store.search(query, top_k=6)
    except Exception:
        vector_hits = []

    tool_res = await retrieve_ground_truth(query, top_k=6)
    tool_chunks = tool_res.data if tool_res.success else []

    # Merge and dedupe by id
    seen = set()
    merged = []
    for item in vector_hits + tool_chunks:
        cid = item.get("id") or item.get("metadata", {}).get("id")
        if cid and cid not in seen:
            seen.add(cid)
            merged.append({
                "id": cid,
                "type": item.get("type") or item.get("metadata", {}).get("type", "plan"),
                "carrier": item.get("carrier") or item.get("metadata", {}).get("carrier", "multi"),
                "content": item.get("content") or item.get("document", ""),
                "metadata": item.get("metadata", {}),
                "source_url": item.get("source_url"),
            })

    # Also pull structured plans via tool for high-precision use later
    plans_tool = await get_plans(
        carrier=None,
        min_lines=intent.get("num_lines"),
        max_price=intent.get("budget_monthly_max"),
        eligibility=intent.get("persona"),
    )

    return {
        "retrieved_context": merged[:8],
        "tool_results": {"plans": plans_tool.data if plans_tool.success else []},
        "current_agent": "Retrieval",
    }
