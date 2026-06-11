"""Strongly typed state for the entire multi-agent graph."""
from __future__ import annotations

from typing import Annotated, Any, Dict, List, Optional, TypedDict

from langgraph.graph import add_messages

from app.schemas.common import (
    ComparisonTable,
    Recommendation,
    RetrievedChunk,
    StructuredIntent,
    UserProfile,
)


class TelecomCopilotState(TypedDict, total=False):
    """Central state object passed between all agents."""

    # Session
    session_id: str
    turn_count: int

    # Conversation
    messages: Annotated[List[Dict[str, str]], add_messages]  # role, content

    # Understanding
    intent: Optional[StructuredIntent]
    user_profile: UserProfile

    # Retrieval
    retrieved_context: List[RetrievedChunk]
    tool_results: Dict[str, Any]

    # Specialist outputs
    specialist_outputs: Dict[str, Any]

    # Decisions
    recommendations: List[Recommendation]
    comparison: Optional[ComparisonTable]

    # Quality & Safety
    confidence: float
    safety_flags: List[str]
    requires_human: bool

    # Final
    final_response: Optional[str]
    suggested_actions: List[str]

    # Observability
    trace_id: Optional[str]
    current_agent: Optional[str]
