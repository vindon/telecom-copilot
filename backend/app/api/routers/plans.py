"""Plans ground-truth endpoint."""
from fastapi import APIRouter

from app.schemas.api import PlanFilter
from app.tools.telecom_tools import get_plans

router = APIRouter(prefix="/plans", tags=["plans"])


@router.get("")
async def list_plans(filter: PlanFilter = None):
    if filter is None:
        filter = PlanFilter()
    result = await get_plans(
        carrier=filter.carrier,
        min_lines=filter.min_lines,
        max_price=filter.max_price,
        eligibility=filter.eligibility,
        international=filter.international,
    )
    return {"success": result.success, "data": result.data, "citations": result.citations}
