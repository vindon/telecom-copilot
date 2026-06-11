"""Specialist nodes (Device, Offer, Coverage, CostOptimization, Eligibility, Comparison, Personalization, Recommendation)."""
from __future__ import annotations

from typing import Any, Dict, List

from app.agents.state import TelecomCopilotState
from app.tools.telecom_tools import get_devices, get_promotions, get_trade_ins, get_coverage, get_eligibility


async def personalization_node(state: TelecomCopilotState) -> Dict[str, Any]:
    profile = state.get("user_profile", {})
    intent = state.get("intent", {})
    # Merge intent into profile for this session
    if intent.get("persona"):
        profile["persona"] = intent["persona"]
    if intent.get("num_lines"):
        profile["family_size"] = intent["num_lines"]
    return {"user_profile": profile, "current_agent": "Personalization"}


async def device_node(state: TelecomCopilotState) -> Dict[str, Any]:
    intent = state.get("intent", {})
    devices = await get_devices()
    trade = await get_trade_ins()
    out = {
        "devices": devices.data if devices.success else [],
        "trade_ins": trade.data if trade.success else [],
    }
    return {"specialist_outputs": {**state.get("specialist_outputs", {}), "device": out}, "current_agent": "Device"}


async def offer_node(state: TelecomCopilotState) -> Dict[str, Any]:
    promos = await get_promotions()
    return {"specialist_outputs": {**state.get("specialist_outputs", {}), "offers": promos.data if promos.success else []}, "current_agent": "Offer"}


async def coverage_node(state: TelecomCopilotState) -> Dict[str, Any]:
    zip_code = (state.get("intent") or {}).get("location_zip")
    cov = await get_coverage(zip_code=zip_code)
    return {"specialist_outputs": {**state.get("specialist_outputs", {}), "coverage": cov.data if cov.success else []}, "current_agent": "Coverage"}


async def eligibility_node(state: TelecomCopilotState) -> Dict[str, Any]:
    persona = (state.get("intent") or {}).get("persona") or (state.get("user_profile") or {}).get("persona", "general")
    elig = await get_eligibility(persona)
    return {"specialist_outputs": {**state.get("specialist_outputs", {}), "eligibility": elig.data if elig.success else {}}, "current_agent": "Eligibility"}


async def cost_optimization_node(state: TelecomCopilotState) -> Dict[str, Any]:
    from app.tools.telecom_tools import calculate_simple_tco, research_current_promos, research_trade_in_values

    plans = state.get("tool_results", {}).get("plans", [])
    devices = state.get("specialist_outputs", {}).get("device", {}).get("devices", [])
    trade_data = state.get("specialist_outputs", {}).get("device", {}).get("trade_ins", [])

    intent = state.get("intent", {})
    lines = intent.get("num_lines") or 1
    traded = intent.get("current_devices", ["iPhone 14"])[0] if intent.get("wants_trade_in") else None

    optimized = []
    for p in plans[:3]:
        # Try live research for freshness (automated agent primary per plan)
        live_promos = await research_current_promos(p["carrier"], plan_id=p["id"])
        live_trade = await research_trade_in_values(p["carrier"], traded_device=traded or "iPhone 14") if traded else None

        trade_credit = 0
        if live_trade and live_trade.success and live_trade.data:
            # Use first realistic value
            tv = live_trade.data[0]
            if "typical_instant_value" in tv:
                trade_credit = tv["typical_instant_value"]
            elif "typical_value_range" in tv:
                trade_credit = 400  # conservative visible average

        tco = calculate_simple_tco(
            p,
            device=devices[0] if devices else None,
            trade_in_credit=trade_credit,
            lines=lines,
            credit_months=p.get("credit_schedule_months"),
        )

        optimized.append({
            "plan_id": p["id"],
            "carrier": p["carrier"],
            "estimated_monthly": tco["effective_monthly_with_approx_taxes"],
            "effective_monthly_after_credits": tco["effective_monthly_with_approx_taxes"],
            "first_year_total": tco["total_first_year_approx"],
            "notes": tco["source_note"],
            "source_url": p.get("source_url"),
            "as_of": p.get("last_verified"),
            "live_research_used": bool(live_promos.success),
        })

    return {"specialist_outputs": {**state.get("specialist_outputs", {}), "cost": optimized}, "current_agent": "CostOptimization"}


async def comparison_node(state: TelecomCopilotState) -> Dict[str, Any]:
    from app.tools.telecom_tools import research_current_promos

    plans = state.get("tool_results", {}).get("plans", [])
    cost_data = state.get("specialist_outputs", {}).get("cost", [])
    cost_by_plan = {c.get("plan_id"): c for c in cost_data}

    if len(plans) < 2:
        return {"current_agent": "Comparison"}

    comparison = {
        "dimensions": ["Effective Monthly (after credits)", "International", "Hotspot", "Streaming", "Rural Strength", "Device Promos / Trade-in", "Source"],
        "rows": [],
        "winner_by_dimension": {},
        "overall_recommendation": "Compare the effective costs and verified benefits from official sources. Verify latest on carrier sites.",
    }
    for p in plans[:3]:
        live = await research_current_promos(p["carrier"], plan_id=p["id"])
        tco = cost_by_plan.get(p["id"], {})
        effective = tco.get("effective_monthly_after_credits") or p.get("monthly_base_4_lines") or p.get("monthly_base_1_line", "—")
        source = p.get("source_url", "curated seed")
        if live.success and live.data:
            source = live.data[0].get("source_url", source) if live.data else source

        comparison["rows"].append({
            "name": f"{p['carrier']} {p['name']}",
            "effective_monthly_after_credits": effective,
            "international": "Yes" if "international" in (p.get("international") or "").lower() else "Limited",
            "hotspot": p.get("hotspot", "—"),
            "streaming": ", ".join(p.get("streaming_included", [])[:2]) or "—",
            "device_promos_trade_in": "See live research or seed for current verified trade-in stacking",
            "source": source,
        })
    return {"comparison": comparison, "current_agent": "ComparisonTable"}


async def recommendation_node(state: TelecomCopilotState) -> Dict[str, Any]:
    from app.tools.telecom_tools import research_current_promos

    plans = state.get("tool_results", {}).get("plans", [])
    cost_data = state.get("specialist_outputs", {}).get("cost", [])
    cost_by_plan = {c["plan_id"]: c for c in cost_data}

    raw_query = ""
    if state.get("messages"):
        last = state["messages"][-1]
        raw_query = (last.get("content", "") if isinstance(last, dict) else str(last)).lower()

    recs = []
    for i, p in enumerate(plans[:3]):
        # Proactive research for latest visible offers
        live = await research_current_promos(p["carrier"], plan_id=p["id"])

        tco = cost_by_plan.get(p["id"], {})
        effective = tco.get("effective_monthly_after_credits") or p.get("monthly_base_4_lines") or p.get("monthly_base_1_line", 80)

        citations = [p.get("source_url", p["id"])]
        if live.success:
            citations.extend([o.get("source_url", "") for o in live.data])

        recs.append({
            "id": f"rec-{p['id']}",
            "rank": i + 1,
            "title": f"{p['carrier']} {p['name']}",
            "carrier": p["carrier"],
            "plan_id": p["id"],
            "estimated_monthly": effective,
            "effective_monthly_after_credits": effective,
            "key_benefits": [
                p.get("notes", "Strong visible option"),
                f"Source: {p.get('source_url')} (as of {p.get('last_verified', 'latest')})",
            ],
            "tradeoffs": ["Higher price" if i == 0 else "Weaker rural in some areas (verify coverage)"],
            "next_actions": ["Confirm your ZIP for coverage", "Check exact trade-in quote on carrier site"],
            "citations": citations,
            "confidence": 0.78,
            "source_url": p.get("source_url"),
            "as_of": p.get("last_verified"),
            "live_research_used": bool(live.success),
        })

    # Visible as alternative only when asked or as postpaid alternative (per user)
    if any(k in raw_query for k in ["budget", "cheap", "affordable", "alternative", "visible", "prepaid", "low cost"]):
        recs.append({
            "id": "rec-visible-alternative",
            "rank": len(recs) + 1,
            "title": "Visible (Verizon MVNO) - Visible or Visible+ as lower-cost alternative to postpaid",
            "carrier": "Visible (Verizon network)",
            "plan_id": None,
            "estimated_monthly": 25,  # from public, but will be overridden by live if called
            "effective_monthly_after_credits": 25,
            "key_benefits": ["Unlimited on Verizon network at lower price", "Suggest only as alternative when budget-focused"],
            "tradeoffs": ["Deprioritized data vs postpaid Verizon", "Fewer perks"],
            "next_actions": ["Check Visible site for current exact pricing and trade deals"],
            "citations": ["https://www.visible.com/"],
            "confidence": 0.7,
            "source_url": "https://www.visible.com/",
            "as_of": "latest",
            "live_research_used": False,
            "note": "Suggested as alternative to postpaid only based on query indicators. Verify directly.",
        })

    return {"recommendations": recs, "current_agent": "Recommendation"}
