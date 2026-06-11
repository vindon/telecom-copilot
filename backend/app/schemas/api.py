"""API request/response schemas."""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from .common import Recommendation, ComparisonTable, StructuredIntent


class ChatRequest(BaseModel):
    session_id: Optional[str] = None
    message: str
    persona_hint: Optional[str] = None
    context: Dict[str, Any] = Field(default_factory=dict)


class ChatResponse(BaseModel):
    session_id: str
    message: str
    recommendations: List[Recommendation] = Field(default_factory=list)
    comparison: Optional[ComparisonTable] = None
    suggested_actions: List[str] = Field(default_factory=list)
    confidence: float = 0.8
    requires_human: bool = False
    trace_id: Optional[str] = None


class PlanFilter(BaseModel):
    carrier: Optional[str] = None
    min_lines: Optional[int] = None
    max_price: Optional[float] = None
    eligibility: Optional[str] = None
    international: Optional[bool] = None


class DeviceQuery(BaseModel):
    brand: Optional[str] = None
    max_price: Optional[float] = None
    for_trade_in: Optional[bool] = None


class CompareRequest(BaseModel):
    plan_ids: List[str] = Field(default_factory=list)
    device_ids: List[str] = Field(default_factory=list)
    context: Dict[str, Any] = Field(default_factory=dict)


class FeedbackRequest(BaseModel):
    session_id: str
    trace_id: Optional[str] = None
    rating: int  # 1-5 or -1/0/1
    comment: Optional[str] = None
    recommendation_ids: List[str] = Field(default_factory=list)
