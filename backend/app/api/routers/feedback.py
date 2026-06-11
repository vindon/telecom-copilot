"""Feedback collection (used for evaluation and improvement)."""
from fastapi import APIRouter

from app.memory.postgres_client import postgres_memory
from app.schemas.api import FeedbackRequest

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("")
async def submit_feedback(body: FeedbackRequest):
    await postgres_memory.save_feedback(body.model_dump())
    return {"success": True, "message": "Thank you — your feedback improves our recommendations."}
