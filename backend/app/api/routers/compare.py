"""Compare endpoint."""
from fastapi import APIRouter

from app.schemas.api import CompareRequest
from app.tools.telecom_tools import compare_plans

router = APIRouter(prefix="/compare", tags=["compare"])


@router.post("")
async def compare(body: CompareRequest):
    if body.plan_ids:
        result = await compare_plans(body.plan_ids)
        return {"success": result.success, "data": result.data, "citations": result.citations}
    return {"success": False, "error": "plan_ids required"}
