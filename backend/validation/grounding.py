"""Strict data grounding and citation validator for TrustCart AI responses."""

from __future__ import annotations

import re

from backend.app.config import REFUSAL_MESSAGE
from backend.app.models import GroundingStatus, PolicySection, Product


def _extract_inr_amounts(text: str) -> list[int]:
    matches = re.findall(r"₹\s*([\d,]+)", text)
    amounts: list[int] = []
    for m in matches:
        digits = m.replace(",", "").strip()
        if digits.isdigit():
            amounts.append(int(digits))
    return amounts


def _extract_product_ids(text: str) -> list[str]:
    return list(dict.fromkeys(m.upper() for m in re.findall(r"\bTC-\d{4,6}\b", text, flags=re.IGNORECASE)))


def _extract_policy_sections(text: str) -> list[str]:
    return list(dict.fromkeys(re.findall(r"Section\s+\d+\.\d+", text, flags=re.IGNORECASE)))


def validate_response(
    reply: str,
    intent: str,
    retrieved_products: list[Product],
    retrieved_policies: list[PolicySection],
    allowed_query_amounts: set[int] | None = None,
) -> tuple[str, GroundingStatus]:
    """Verify every factual claim, Product ID, price (₹), and Policy Section against retrieved truth."""
    valid_product_map = {p.id.upper(): p for p in retrieved_products}
    valid_policy_map = {s.section_id.lower(): s for s in retrieved_policies}

    valid_prices: set[int] = {p.price_inr for p in retrieved_products}
    for s in retrieved_policies:
        valid_prices.update(_extract_inr_amounts(s.content))
    if allowed_query_amounts:
        valid_prices.update(allowed_query_amounts)

    cited_pids = _extract_product_ids(reply)
    cited_sections = _extract_policy_sections(reply)
    mentioned_prices = _extract_inr_amounts(reply)

    unverified_claims: list[str] = []
    hallucinated_prices = 0

    for pid in cited_pids:
        if pid not in valid_product_map:
            unverified_claims.append(f"Unverified Product ID: {pid}")

    for sec in cited_sections:
        if sec.lower() not in valid_policy_map:
            unverified_claims.append(f"Unverified Policy Section: {sec}")

    for amt in mentioned_prices:
        if amt not in valid_prices:
            unverified_claims.append(f"Unverified price: ₹{amt:,}")
            hallucinated_prices += 1

    # Ensure factual responses contain citations
    if intent in {"product_discovery", "comparison"} and retrieved_products and not cited_pids:
        unverified_claims.append("Missing Product ID citation for product claim")
    if intent == "policy" and retrieved_policies and not cited_sections:
        unverified_claims.append("Missing Policy Section citation for policy claim")

    if unverified_claims:
        safe_reply = REFUSAL_MESSAGE
        return safe_reply, GroundingStatus(
            verified=False,
            cited_product_ids=[],
            cited_policy_sections=[],
            unverified_claims=unverified_claims,
            hallucinated_prices_blocked=hallucinated_prices,
        )

    return reply, GroundingStatus(
        verified=True,
        cited_product_ids=cited_pids,
        cited_policy_sections=cited_sections,
        unverified_claims=[],
        hallucinated_prices_blocked=0,
    )
