"""Devices endpoint."""
from fastapi import APIRouter

from app.schemas.api import DeviceQuery
from app.tools.telecom_tools import get_devices

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("")
async def list_devices(query: DeviceQuery = None):
    if query is None:
        query = DeviceQuery()
    result = await get_devices(brand=query.brand, max_price=query.max_price)
    return {"success": result.success, "data": result.data, "citations": result.citations}
