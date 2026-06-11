"""Tests for core telecom tools. Grounded in seed data."""
import asyncio
import pytest

from app.tools.telecom_tools import (
    get_plans,
    get_devices,
    get_promotions,
    get_trade_ins,
    get_coverage,
    get_eligibility,
    compare_plans,
)


@pytest.mark.asyncio
async def test_get_plans_filters():
    result = await get_plans(carrier="Verizon", min_lines=4)
    assert result.success
    assert len(result.data) >= 1
    assert all("Verizon" in p["carrier"] for p in result.data)
    assert any("verizon" in c.lower() for c in result.citations)


@pytest.mark.asyncio
async def test_get_eligibility_military():
    result = await get_eligibility("military")
    assert result.success
    assert "military" in result.data["eligibility_tags"]


@pytest.mark.asyncio
async def test_compare_plans():
    result = await compare_plans(["verizon-unlimited-plus", "tmobile-experience-beyond"])
    assert result.success
    assert "plans" in result.data


@pytest.mark.asyncio
async def test_get_devices():
    result = await get_devices(brand="Apple")
    assert result.success
    assert any("iPhone" in d["model"] for d in result.data)
