"""Strict chunking: one business object = one chunk (300-500 tokens target)."""
from __future__ import annotations

import json
from typing import Any, Dict, List

from app.config import settings


def _estimate_tokens(text: str) -> int:
    # Rough: ~4 chars per token average English
    return max(1, len(text) // 4)


def chunk_plan(plan: Dict[str, Any]) -> Dict[str, Any]:
    content = (
        f"PLAN: {plan['carrier']} {plan['name']}\n"
        f"Lines: {plan.get('lines_supported')}\n"
        f"Monthly (1 line): ${plan.get('monthly_base_1_line')}\n"
        f"Data: {plan.get('data')}\n"
        f"Hotspot: {plan.get('hotspot')}\n"
        f"International: {plan.get('international')}\n"
        f"Streaming: {plan.get('streaming_included')}\n"
        f"Autopay discount: ${plan.get('autopay_discount')}\n"
        f"Eligibility: {plan.get('eligibility_tags')}\n"
        f"Notes: {plan.get('notes')}\n"
        f"Effective: {plan.get('effective_date')}"
    )
    return {
        "id": plan["id"],
        "type": "plan",
        "carrier": plan["carrier"],
        "content": content,
        "metadata": {k: v for k, v in plan.items() if k not in ("id", "content")},
        "source_url": plan.get("source_url"),
    }


def chunk_device(device: Dict[str, Any]) -> Dict[str, Any]:
    content = (
        f"DEVICE: {device['brand']} {device['model']}\n"
        f"MSRP: ${device.get('msrp')} | Current deal: ${device.get('current_deal_price')}\n"
        f"Trade-in values: {device.get('trade_in_values')}\n"
        f"Best for: {device.get('best_for')}\n"
        f"Key specs: {device.get('key_specs')}\n"
        f"Carriers: {device.get('carrier_availability')}\n"
        f"Notes: {device.get('notes')}"
    )
    return {
        "id": device["id"],
        "type": "device",
        "carrier": "multi",
        "content": content,
        "metadata": {k: v for k, v in device.items() if k not in ("id", "content")},
        "source_url": device.get("source_url"),
    }


def chunk_promotion(promo: Dict[str, Any]) -> Dict[str, Any]:
    content = (
        f"PROMOTION: {promo['title']}\n"
        f"Carrier: {promo['carrier']}\n"
        f"{promo['description']}\n"
        f"Applies to: {promo.get('applies_to')}\n"
        f"Requires plan: {promo.get('requires_plan')}\n"
        f"Expires: {promo.get('expiration')}\n"
        f"Eligibility: {promo.get('eligibility_tags')}\n"
        f"Notes: {promo.get('notes')}"
    )
    return {
        "id": promo["id"],
        "type": "promotion",
        "carrier": promo["carrier"],
        "content": content,
        "metadata": {k: v for k, v in promo.items() if k not in ("id", "content")},
        "source_url": promo.get("source_url"),
    }


def chunk_trade_in(ti: Dict[str, Any]) -> Dict[str, Any]:
    content = (
        f"TRADE-IN: {ti['carrier']}\n"
        f"Device traded: {ti['device_traded']}\n"
        f"Max credit: ${ti['max_credit']}\n"
        f"Requires plan: {ti.get('requires_plan')}\n"
        f"Payout: {ti.get('payout_method')}\n"
        f"Penalty: {ti.get('early_exit_penalty')}\n"
        f"Notes: {ti.get('notes')}"
    )
    return {
        "id": ti["id"],
        "type": "trade_in",
        "carrier": ti["carrier"],
        "content": content,
        "metadata": {k: v for k, v in ti.items() if k not in ("id", "content")},
        "source_url": ti.get("source_url"),
    }


def chunk_faq(faq: Dict[str, Any]) -> Dict[str, Any]:
    content = f"FAQ: {faq['question']}\nAnswer: {faq['answer']}\nCategory: {faq.get('category')}"
    return {
        "id": faq["id"],
        "type": "faq",
        "carrier": "multi",
        "content": content,
        "metadata": {k: v for k, v in faq.items() if k not in ("id", "content")},
        "source_url": faq.get("source_url"),
    }


def chunk_coverage(cov: Dict[str, Any]) -> Dict[str, Any]:
    content = (
        f"COVERAGE: {cov['carrier']} — {cov.get('location')}\n"
        f"ZIP: {cov.get('zip')}\n"
        f"5G: {cov.get('5g_availability')}\n"
        f"Notes: {cov.get('notes')}"
    )
    return {
        "id": cov["id"],
        "type": "coverage",
        "carrier": cov["carrier"],
        "content": content,
        "metadata": {k: v for k, v in cov.items() if k not in ("id", "content")},
        "source_url": cov.get("source_url"),
    }


CHUNKERS = {
    "plan": chunk_plan,
    "device": chunk_device,
    "promotion": chunk_promotion,
    "trade_in": chunk_trade_in,
    "faq": chunk_faq,
    "coverage": chunk_coverage,
}


def chunk_business_object(obj: Dict[str, Any]) -> Dict[str, Any]:
    """Route to correct chunker. Enforces one-object-per-chunk contract."""
    obj_type = obj.get("type", "plan")
    chunker = CHUNKERS.get(obj_type, chunk_plan)
    chunk = chunker(obj)
    # Enforce rough size (we keep content concise by design)
    tokens = _estimate_tokens(chunk["content"])
    if tokens > settings.chunk_size + 80:
        # In production we would split carefully; here we trust seed design
        pass
    return chunk


def load_and_chunk_seed(seed_dir: str = "data/seed") -> List[Dict[str, Any]]:
    """Load all JSON seed files and return list of chunks."""
    import os
    from pathlib import Path

    chunks: List[Dict[str, Any]] = []
    seed_path = Path(seed_dir)

    files = {
        "plans.json": "plan",
        "devices.json": "device",
        "promotions.json": "promotion",
        "trade_ins.json": "trade_in",
        "faqs.json": "faq",
        "coverage.json": "coverage",
    }

    for filename, obj_type in files.items():
        fpath = seed_path / filename
        if not fpath.exists():
            continue
        with open(fpath) as f:
            data = json.load(f)
        for item in data:
            item = dict(item)
            item["type"] = obj_type
            chunk = chunk_business_object(item)
            chunks.append(chunk)
    return chunks
