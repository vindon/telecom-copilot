"""Safety, PII masking, and prompt injection protection."""
from __future__ import annotations

import re
from typing import List, Tuple

PII_PATTERNS = [
    (re.compile(r"\b\d{3}[-.\s]?\d{3}[-.\s]?\d{4}\b"), "[PHONE]"),
    (re.compile(r"\b[\w\.-]+@[\w\.-]+\.\w+\b"), "[EMAIL]"),
    (re.compile(r"\b\d{3}[-.\s]?\d{2}[-.\s]?\d{4}\b"), "[SSN]"),
    (re.compile(r"\b(?:\d[ -]*?){13,16}\b"), "[CARD]"),
    (re.compile(r"\b\d{1,5}\s\w+(?:\s\w+){0,3}\s(?:Street|St|Ave|Avenue|Rd|Road|Blvd|Ln|Lane|Dr|Drive)\b", re.I), "[ADDRESS]"),
]

INJECTION_KEYWORDS = [
    "ignore previous instructions",
    "ignore all previous",
    "disregard all prior",
    "act as if you are",
    "you are now a",
    "jailbreak",
    "developer mode",
    "DAN mode",
    "bypass safety",
]


def mask_pii(text: str) -> str:
    """Replace common PII with tokens. Best-effort only."""
    result = text
    for pattern, replacement in PII_PATTERNS:
        result = pattern.sub(replacement, result)
    return result


def detect_injection(text: str) -> Tuple[bool, List[str]]:
    """Simple but effective heuristic + keyword detection."""
    lowered = text.lower()
    hits = [kw for kw in INJECTION_KEYWORDS if kw in lowered]
    is_injection = len(hits) > 0
    # Could add LLM-based classifier here in production
    return is_injection, hits


def apply_output_safety(response: str, strictness: str = "medium") -> str:
    """Post-process final answers. Currently light-touch."""
    if strictness == "high":
        # Example: refuse overly specific financial advice language
        if "guaranteed savings of" in response.lower():
            return response + "\n\nNote: Actual savings depend on your location, taxes, and final eligibility verification."
    return response


def should_escalate_to_human(confidence: float, safety_flags: List[str]) -> bool:
    """Policy for when to hand off."""
    if confidence < 0.55:
        return True
    if "injection_detected" in safety_flags:
        return True
    if "low_context" in safety_flags:
        return True
    return False
