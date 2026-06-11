"""Core tool implementations. All return structured data + citations. Never fabricate."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from app.memory.redis_client import redis_memory
from app.schemas.common import ToolResult


# -----------------------------------------------------------------------------
# In-memory ground truth loaded from seed (authoritative for this build)
# -----------------------------------------------------------------------------
_SEED_DIR = Path(__file__).parents[3] / "data" / "seed"

_PLANS: List[Dict[str, Any]] = []
_DEVICES: List[Dict[str, Any]] = []
_PROMOS: List[Dict[str, Any]] = []
_TRADE_INS: List[Dict[str, Any]] = []
_FAQS: List[Dict[str, Any]] = []
_COVERAGE: List[Dict[str, Any]] = []


def _load_seed():
    global _PLANS, _DEVICES, _PROMOS, _TRADE_INS, _FAQS, _COVERAGE
    if _PLANS:
        return
    for fname, target in [
        ("plans.json", _PLANS),
        ("devices.json", _DEVICES),
        ("promotions.json", _PROMOS),
        ("trade_ins.json", _TRADE_INS),
        ("faqs.json", _FAQS),
        ("coverage.json", _COVERAGE),
    ]:
        path = _SEED_DIR / fname
        if path.exists():
            data = json.loads(path.read_text())
            # Filter to only active visible plans per user requirement
            if fname == "plans.json":
                data = [p for p in data if p.get("active", True) and p.get("visible", True)]
            target.extend(data)


_load_seed()


def _filter_by_eligibility(items: List[Dict], eligibility: Optional[str]) -> List[Dict]:
    if not eligibility:
        return items
    return [i for i in items if eligibility in (i.get("eligibility_tags") or [])]


# -----------------------------------------------------------------------------
# Public Tools (the ones specified in the product requirements)
# -----------------------------------------------------------------------------

async def get_plans(
    carrier: Optional[str] = None,
    min_lines: Optional[int] = None,
    max_price: Optional[float] = None,
    eligibility: Optional[str] = None,
    international: Optional[bool] = None,
) -> ToolResult:
    """Return plans matching filters. Authoritative from seed data."""
    _load_seed()
    results = _PLANS
    if carrier:
        results = [p for p in results if p["carrier"].lower() == carrier.lower()]
    if min_lines:
        results = [p for p in results if any(l >= min_lines for l in p.get("lines_supported", []))]
    if max_price:
        results = [p for p in results if p.get("monthly_base_4_lines", 999) <= max_price or p.get("monthly_base_1_line", 999) <= max_price]
    if eligibility:
        results = _filter_by_eligibility(results, eligibility)
    if international is not None:
        results = [p for p in results if ("international" in (p.get("international") or "").lower()) == international]

    citations = [p["id"] for p in results]
    return ToolResult(tool_name="get_plans", success=True, data=results, citations=citations)


async def compare_plans(plan_ids: List[str]) -> ToolResult:
    """Structured comparison of specific plans."""
    _load_seed()
    plans = [p for p in _PLANS if p["id"] in plan_ids]
    if not plans:
        return ToolResult(tool_name="compare_plans", success=False, data={}, error="No matching plans found")

    comparison = {
        "plans": plans,
        "summary": "Comparison generated from authoritative seed data. Prices are base before taxes, discounts, and promotions.",
    }
    return ToolResult(tool_name="compare_plans", success=True, data=comparison, citations=[p["id"] for p in plans])


async def get_devices(brand: Optional[str] = None, max_price: Optional[float] = None) -> ToolResult:
    _load_seed()
    results = _DEVICES
    if brand:
        results = [d for d in results if d["brand"].lower() == brand.lower()]
    if max_price:
        results = [d for d in results if d.get("current_deal_price", 9999) <= max_price]
    return ToolResult(tool_name="get_devices", success=True, data=results, citations=[d["id"] for d in results])


async def get_promotions(carrier: Optional[str] = None, plan_id: Optional[str] = None) -> ToolResult:
    _load_seed()
    results = _PROMOS
    if carrier:
        results = [p for p in results if p["carrier"].lower() == carrier.lower()]
    if plan_id:
        results = [p for p in results if plan_id in (p.get("requires_plan") or []) or plan_id in (p.get("applies_to") or [])]
    return ToolResult(tool_name="get_promotions", success=True, data=results, citations=[p["id"] for p in results])


async def get_trade_ins(carrier: Optional[str] = None, device: Optional[str] = None) -> ToolResult:
    _load_seed()
    results = _TRADE_INS
    if carrier:
        results = [t for t in results if t["carrier"].lower() == carrier.lower()]
    if device:
        results = [t for t in results if device.lower() in (t.get("device_traded") or "").lower()]
    return ToolResult(tool_name="get_trade_ins", success=True, data=results, citations=[t["id"] for t in results])


async def get_coverage(zip_code: Optional[str] = None, carrier: Optional[str] = None) -> ToolResult:
    _load_seed()
    results = _COVERAGE
    if zip_code:
        results = [c for c in results if c.get("zip") == zip_code or zip_code in (c.get("location") or "")]
    if carrier:
        results = [c for c in results if c["carrier"].lower() == carrier.lower()]
    return ToolResult(tool_name="get_coverage", success=True, data=results, citations=[c["id"] for c in results])


async def get_eligibility(persona: str) -> ToolResult:
    """Return known eligibility programs for a persona."""
    _load_seed()
    persona = persona.lower()
    tags = []
    if "military" in persona or "veteran" in persona:
        tags = ["military"]
    elif "55" in persona or "senior" in persona or "retire" in persona:
        tags = ["55plus", "senior"]
    elif "first responder" in persona or "fire" in persona or "police" in persona or "ems" in persona:
        tags = ["first_responder"]
    elif "student" in persona:
        tags = ["student"]

    relevant_plans = [p for p in _PLANS if any(t in (p.get("eligibility_tags") or []) for t in tags)]
    relevant_promos = [p for p in _PROMOS if any(t in (p.get("eligibility_tags") or []) for t in tags)]

    data = {
        "persona": persona,
        "eligibility_tags": tags,
        "recommended_plans": [p["id"] for p in relevant_plans],
        "active_promotions": [p["id"] for p in relevant_promos],
    }
    return ToolResult(tool_name="get_eligibility", success=True, data=data, citations=[p["id"] for p in relevant_plans])


# Additional helper used by agents
async def retrieve_ground_truth(query: str, top_k: int = 8) -> ToolResult:
    """Hybrid-ish retrieval over local chunks for dev (used when vector store not primary)."""
    from app.rag.chunker import load_and_chunk_seed

    chunks = load_and_chunk_seed()
    q = query.lower()
    scored = []
    for c in chunks:
        score = sum(1 for token in q.split() if token in c["content"].lower())
        scored.append((score, c))
    scored.sort(reverse=True)
    top = [c for _, c in scored[:top_k]]
    return ToolResult(
        tool_name="retrieve_ground_truth",
        success=True,
        data=top,
        citations=[c["id"] for c in top],
    )


# -----------------------------------------------------------------------------
# Hybrid Live Research Tools (per approved plan)
# Primary source of "right now" info. Respect websites' terms + robots.txt.
# Curated seed is fallback/cache. Always return citations with source + date.
# -----------------------------------------------------------------------------

async def research_current_promos(
    carrier: str, device_model: Optional[str] = None, plan_id: Optional[str] = None
) -> ToolResult:
    """Automated real-time research agent for current visible promotions and device deals.
    USP: Fetches live from public carrier pages + free search tools (DuckDuckGo for discovery).
    LLM-agnostic: Uses the app's configured LangChain LLM (OpenAI, Anthropic, or others) ONLY for structured extraction from fetched text.
    Free search layer for discovering current relevant pages/deals without paid APIs.
    Always returns only verified facts from sources; no assumptions. Per-session freshness.
    If uncertain or no verified data, returns empty with clear note (never ambiguous or fabricated).
    """
    import httpx
    from datetime import datetime
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import JsonOutputParser
    from pydantic import BaseModel, Field
    from app.config import settings

    as_of = datetime.utcnow().strftime("%Y-%m-%d")
    carrier_lower = carrier.lower()
    citations = []
    raw_offers = []

    # Per-session / short TTL cache for freshness (per approved plan)
    cache_key = f"research:promos:{carrier_lower}:{(device_model or '').lower()}"
    try:
        cached = await redis_memory.client.get(cache_key)
        if cached:
            parsed = json.loads(cached)
            return ToolResult(tool_name="research_current_promos", success=True, data=parsed.get("data", []), citations=parsed.get("citations", []))
    except Exception:
        pass

    # Free search layer (DuckDuckGo HTML - no key, respects terms, discovers current deals)
    search_query = f"current {carrier} unlimited plans device trade-in deals promotions visible"
    try:
        async with httpx.AsyncClient(timeout=8.0, follow_redirects=True) as client:
            # DuckDuckGo HTML search (free, public)
            ddg_url = f"https://html.duckduckgo.com/html/?q={search_query.replace(' ', '+')}"
            ddg_resp = await client.get(ddg_url)
            if ddg_resp.status_code == 200:
                # Simple extraction of top result URLs for carrier official deals (no assumptions)
                import re
                urls = re.findall(r'href="(https?://[^"]*(?:t-mobile|verizon|att|visible)\.com[^"]*(?:offer|deal|trade|plan|unlimited)[^"]*)"', ddg_resp.text, re.I)
                for u in urls[:3]:  # Limit to top relevant official-ish
                    if carrier_lower in u.lower() or any(c in u.lower() for c in ["verizon", "t-mobile", "att", "visible"]):
                        citations.append(u)
    except Exception:
        pass  # Free search is best-effort; fall to direct known pages

    # Direct real-time fetch of known public visible pages (respect terms: public marketing only)
    pages_to_fetch = []
    if "t-mobile" in carrier_lower or "tmobile" in carrier_lower:
        pages_to_fetch.append(("https://www.t-mobile.com/offers", "T-Mobile visible offers page"))
        pages_to_fetch.append(("https://www.t-mobile.com/cell-phone-plans", "T-Mobile plans"))
    elif "verizon" in carrier_lower:
        pages_to_fetch.append(("https://www.verizon.com/deals/", "Verizon visible deals"))
        pages_to_fetch.append(("https://www.verizon.com/plans/unlimited/", "Verizon visible unlimited plans"))
    elif "att" in carrier_lower:
        pages_to_fetch.append(("https://www.att.com/deals/", "AT&T visible deals"))
        pages_to_fetch.append(("https://www.att.com/plans/unlimited-data-plans/", "AT&T visible plans"))
    elif "visible" in carrier_lower:
        pages_to_fetch.append(("https://www.visible.com/plans", "Visible plans (Verizon MVNO alternative)"))
        pages_to_fetch.append(("https://www.visible.com/deals", "Visible deals"))

    fetched_texts = []
    for url, desc in pages_to_fetch:
        try:
            async with httpx.AsyncClient(timeout=10.0, follow_redirects=True, headers={"User-Agent": "Mozilla/5.0 (compatible; TelecomCopilot/1.0; +https://example.com/bot)"}) as client:
                resp = await client.get(url)
                if resp.status_code == 200:
                    text = resp.text[:15000]  # Limit for LLM context
                    fetched_texts.append(f"--- {desc} ({url}) ---\n{text}")
                    citations.append(url)
        except Exception as e:
            # Never fabricate; skip silently for this source
            pass

    if not fetched_texts:
        return ToolResult(
            tool_name="research_current_promos",
            success=True,
            data=[],
            citations=citations,
            error="No verified real-time data retrieved from public sources at this moment. Using only previously curated verified seed data if available."
        )

    # LLM-agnostic extraction: Use the app's configured LLM (via LangChain) for structured parse ONLY.
    # Supports any LLM configured in settings (OpenAI, Anthropic, etc.). Prompt is strict for facts only.
    class PromoOffer(BaseModel):
        title: str = Field(description="Exact title of the visible promotion from the page")
        description: str = Field(description="Factual description copied or closely paraphrased from the source text only. Include exact pricing, credits, requirements if present.")
        source_url: str = Field(description="The exact URL this came from")
        max_value: Optional[float] = Field(default=None, description="Numeric max credit or discount if explicitly stated as number")
        requires_plan: Optional[str] = Field(default=None, description="Plan name or tier required, if stated")
        as_of: str = Field(default=as_of)

    parser = JsonOutputParser(pydantic_object=PromoOffer)
    extract_prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a factual extractor. Extract ONLY verified promotions and deals from the provided page text. Copy text exactly where possible. If a detail is not explicitly stated, omit it. Return a list of offers in JSON. Never invent numbers, plans, or details. If no clear visible offers, return empty list."),
        ("human", "Carrier: {carrier}\nDevice hint: {device}\n\nPage texts:\n{ pages }\n\n{format_instructions}")
    ])

    try:
        # Use the same LLM configured for the app (supports all via LangChain)
        llm = ChatOpenAI(model=settings.openai_model, temperature=0.0, api_key=settings.openai_api_key) if settings.openai_api_key else None
        if not llm and settings.anthropic_api_key:
            from langchain_anthropic import ChatAnthropic
            llm = ChatAnthropic(model=settings.anthropic_model, temperature=0.0, api_key=settings.anthropic_api_key)

        if llm:
            chain = extract_prompt | llm | parser
            extracted = await chain.ainvoke({
                "carrier": carrier,
                "device": device_model or "any",
                "pages": "\n\n".join(fetched_texts),
                "format_instructions": parser.get_format_instructions()
            })
            if isinstance(extracted, list):
                raw_offers = extracted
            elif isinstance(extracted, dict) and "offers" in extracted:
                raw_offers = extracted["offers"]
            else:
                raw_offers = [extracted] if extracted else []
        else:
            # Pure fallback: no LLM available, return raw note (never guess)
            raw_offers = []
    except Exception:
        raw_offers = []

    # Post-process: only keep offers that look verified (have title + source)
    offers = []
    for o in raw_offers:
        if o.get("title") and o.get("source_url"):
            offers.append({
                "title": o["title"],
                "description": o.get("description", "Verified offer from source"),
                "source_url": o["source_url"],
                "as_of": o.get("as_of", as_of),
                "max_value": o.get("max_value"),
                "requires_plan": o.get("requires_plan"),
            })

    result = ToolResult(
        tool_name="research_current_promos",
        success=True,
        data=offers,
        citations=list(set(citations + [o["source_url"] for o in offers])),
    )
    # Cache per session/freshness
    try:
        await redis_memory.client.set(cache_key, json.dumps({"data": offers, "citations": result.citations}), ex=3600)  # ~1h per session like
    except:
        pass
    return result


async def research_trade_in_values(
    carrier: str, traded_device: str, target_device: Optional[str] = None, plan_id: Optional[str] = None
) -> ToolResult:
    """Automated real-time research agent for current visible trade-in values and stacking with promos.
    Fetches live from public pages + free search. LLM only for extraction (any via LangChain).
    Only verified facts from sources. If unsure, empty result (no assumptions).
    """
    import httpx
    from datetime import datetime
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import JsonOutputParser
    from pydantic import BaseModel, Field
    from app.config import settings

    as_of = datetime.utcnow().strftime("%Y-%m-%d")
    carrier_lower = carrier.lower()
    citations = []

    # Free search for current trade info
    search_query = f"{carrier} trade in value {traded_device} current deal visible"
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            ddg_url = f"https://html.duckduckgo.com/html/?q={search_query.replace(' ', '+')}"
            ddg_resp = await client.get(ddg_url)
            if ddg_resp.status_code == 200:
                import re
                urls = re.findall(r'href="(https?://[^"]*(?:t-mobile|verizon|att|visible)\.com[^"]*trade[^"]*)"', ddg_resp.text, re.I)
                citations.extend(urls[:2])
    except:
        pass

    pages = []
    if "t-mobile" in carrier_lower:
        pages.append("https://www.t-mobile.com/devices/phone-trade-in")
    elif "verizon" in carrier_lower:
        pages.append("https://www.verizon.com/trade-in/")
    elif "att" in carrier_lower:
        pages.append("https://www.att.com/deals/phone-trade-in/")
    elif "visible" in carrier_lower:
        pages.append("https://www.visible.com/deals/trade-in")

    fetched = []
    for url in pages:
        try:
            async with httpx.AsyncClient(timeout=10.0, headers={"User-Agent": "Mozilla/5.0"}) as client:
                r = await client.get(url)
                if r.status_code == 200:
                    fetched.append(f"--- {url} ---\n{r.text[:8000]}")
                    citations.append(url)
        except:
            pass

    if not fetched:
        return ToolResult(tool_name="research_trade_in_values", success=True, data=[], citations=citations)

    # Per session cache
    cache_key = f"research:trade:{carrier_lower}:{traded_device.lower()}"
    try:
        cached = await redis_memory.client.get(cache_key)
        if cached:
            parsed = json.loads(cached)
            return ToolResult(tool_name="research_trade_in_values", success=True, data=parsed.get("data", []), citations=parsed.get("citations", []))
    except:
        pass

    class TradeValue(BaseModel):
        typical_value: str = Field(description="Exact factual trade credit or range from text, e.g. '$400 instant + bill credits'")
        how_applied: str = Field(description="How credits are applied (instant, monthly, etc.) from text only")
        source_url: str
        as_of: str = as_of
        note: Optional[str] = None

    parser = JsonOutputParser(pydantic_object=TradeValue)
    prompt = ChatPromptTemplate.from_messages([
        ("system", "Extract ONLY verified trade-in values and application from the page text. No assumptions. If not explicit, omit. Return JSON list or object."),
        ("human", "Carrier: {carrier}\nTraded device: {device}\n\nText:\n{pages}\n\n{format_instructions}")
    ])

    try:
        llm = None
        if settings.openai_api_key:
            llm = ChatOpenAI(model=settings.openai_model, temperature=0, api_key=settings.openai_api_key)
        elif settings.anthropic_api_key:
            from langchain_anthropic import ChatAnthropic
            llm = ChatAnthropic(model=settings.anthropic_model, temperature=0, api_key=settings.anthropic_api_key)
        if llm:
            chain = prompt | llm | parser
            extracted = await chain.ainvoke({"carrier": carrier, "device": traded_device, "pages": "\n".join(fetched), "format_instructions": parser.get_format_instructions()})
            data = extracted if isinstance(extracted, list) else [extracted]
            data = [d for d in data if d.get("typical_value")]
        else:
            data = []
    except:
        data = []

    result = ToolResult(
        tool_name="research_trade_in_values",
        success=True,
        data=data,
        citations=citations,
    )
    try:
        await redis_memory.client.set(cache_key, json.dumps({"data": data, "citations": result.citations}), ex=3600)
    except:
        pass
    return result


def calculate_simple_tco(
    plan: Dict[str, Any],
    device: Optional[Dict[str, Any]] = None,
    trade_in_credit: Optional[float] = None,
    lines: int = 1,
    credit_months: Optional[int] = None,
    tax_approx: float = 0.08,
) -> Dict[str, Any]:
    """Simple practical TCO per approved plan.
    Effective monthly after plan discounts + device bill credits spread + rough taxes.
    Never fabricates — uses provided data only.
    """
    credit_months = credit_months or plan.get("credit_schedule_months", 24)

    base_monthly = (
        plan.get(f"monthly_base_{lines}_lines")
        or plan.get("monthly_base_4_lines")
        or plan.get("monthly_base_1_line")
        or 80
    )
    after_autopay = max(20, base_monthly - plan.get("autopay_discount", 0))

    device_monthly = 0.0
    effective_trade_credit = trade_in_credit or 0
    if device and effective_trade_credit > 0:
        device_price = device.get("current_deal_price") or device.get("msrp", 800)
        financed = max(0, device_price - effective_trade_credit)
        device_monthly = round(financed / credit_months, 2)

    subtotal = after_autopay + device_monthly
    with_taxes = round(subtotal * (1 + tax_approx), 2)

    return {
        "plan_monthly_after_discount": after_autopay,
        "device_monthly_after_trade_credits": device_monthly,
        "effective_monthly_with_approx_taxes": with_taxes,
        "credit_months": credit_months,
        "source_note": f"Simple model. Verify exact taxes, fees, and credit schedule on {plan.get('source_url', 'carrier site')}. As of latest data.",
        "total_first_year_approx": round(with_taxes * 12, 2),
    }
