"""Core domain schemas used across agents, tools, and API."""
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class StructuredIntent(BaseModel):
    """Extracted user intent and constraints."""
    persona: Optional[str] = None  # Family, Senior, GenZ, Military, etc.
    num_lines: Optional[int] = None
    budget_monthly_max: Optional[float] = None
    primary_usage: List[str] = Field(default_factory=list)  # streaming, gaming, travel, work
    current_carrier: Optional[str] = None
    current_devices: List[str] = Field(default_factory=list)
    wants_trade_in: bool = False
    travel_international: bool = False
    travel_frequency: Optional[str] = None
    location_zip: Optional[str] = None
    must_have_features: List[str] = Field(default_factory=list)
    nice_to_have: List[str] = Field(default_factory=list)
    raw_query: str = ""


class UserProfile(BaseModel):
    """Persisted or session user profile."""
    persona: Optional[str] = None
    family_size: Optional[int] = None
    budget_sensitivity: Literal["low", "medium", "high"] = "medium"
    coverage_priority: Literal["urban", "rural", "balanced"] = "balanced"
    device_preference: Optional[str] = None
    previous_recommendations: List[str] = Field(default_factory=list)
    eligibility: List[str] = Field(default_factory=list)  # military, 55plus, student, first_responder


class RetrievedChunk(BaseModel):
    """One grounded business object from RAG."""
    id: str
    type: Literal["plan", "device", "promotion", "faq", "trade_in", "coverage"]
    carrier: str
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    score: Optional[float] = None
    source_url: Optional[str] = None


class Recommendation(BaseModel):
    """A single recommendation (plan, device bundle, or full package)."""
    id: str
    rank: int
    title: str
    carrier: str
    plan_id: Optional[str] = None
    device_id: Optional[str] = None
    estimated_monthly: float
    first_year_total: Optional[float] = None
    key_benefits: List[str] = Field(default_factory=list)
    tradeoffs: List[str] = Field(default_factory=list)
    next_actions: List[str] = Field(default_factory=list)
    citations: List[str] = Field(default_factory=list)  # chunk ids
    confidence: float = 0.75


class ComparisonTable(BaseModel):
    """Objective comparison of 2-4 options."""
    dimensions: List[str]
    rows: List[Dict[str, Any]]
    winner_by_dimension: Dict[str, str]
    overall_recommendation: str
    citations: List[str] = Field(default_factory=list)


class ToolResult(BaseModel):
    """Standard wrapper for tool outputs."""
    tool_name: str
    success: bool
    data: Any
    citations: List[str] = Field(default_factory=list)
    error: Optional[str] = None


class SessionState(BaseModel):
    """Lightweight persisted session snapshot."""
    session_id: str
    user_profile: UserProfile = Field(default_factory=UserProfile)
    last_intent: Optional[StructuredIntent] = None
    last_recommendations: List[Recommendation] = Field(default_factory=list)
    turn_count: int = 0
