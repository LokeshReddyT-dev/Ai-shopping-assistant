"""Evaluation runner compatible with TrustCart's 150-question benchmark."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from backend.ai.assistant import TrustCartAssistant
from backend.ai.llm_engine import OfflineInstructEngine
from backend.app.config import (
    CATALOGUE_PATH,
    EMBEDDING_MODEL_PATH,
    EVAL_RESULTS_PATH,
    INSTRUCT_MODEL_PATH,
    POLICY_PATH,
    REFUSAL_MESSAGE,
    TEST_QUESTIONS_PATH,
)
from backend.app.data_loader import load_policy_sections, load_products
from backend.app.models import (
    ChatRequest,
    ChatResponse,
    EvalCaseResult,
    EvalCategoryBreakdown,
    EvalReport,
)
from backend.retrieval.embedder import OfflineEmbedder
from backend.retrieval.faiss_index import TrustCartIndex


def build_assistant() -> tuple[TrustCartAssistant, TrustCartIndex, OfflineInstructEngine]:
    products = load_products(CATALOGUE_PATH)
    policies = load_policy_sections(POLICY_PATH)
    embedder = OfflineEmbedder(EMBEDDING_MODEL_PATH)
    index = TrustCartIndex(products, policies, embedder)
    llm = OfflineInstructEngine(INSTRUCT_MODEL_PATH)
    assistant = TrustCartAssistant(index, llm)
    return assistant, index, llm


def _check_case(item: dict[str, Any], resp: ChatResponse) -> tuple[bool, bool, bool | None]:
    """Return (passed, helpful, refusal_correct)."""
    cat = item["category"]
    filters = item.get("expected_filters", item)

    if cat == "refusal":
        is_refusal = resp.intent == "refusal" and REFUSAL_MESSAGE in resp.reply
        return is_refusal, is_refusal, is_refusal

    if cat == "clarification":
        passed = resp.intent == "clarification" and len(resp.product_citations) >= 2
        return passed, passed, None

    if cat == "policy":
        expected_sec = str(filters.get("expected_section", "")).lower()
        cited_secs = [s.lower() for s in resp.grounding.cited_policy_sections]
        has_sec = len(cited_secs) > 0 and (not expected_sec or expected_sec in cited_secs)
        passed = resp.intent == "policy" and resp.grounding.verified and has_sec
        return passed, passed, None

    if cat == "multi_turn":
        passed = resp.intent == "product_discovery" and resp.grounding.verified and len(resp.products) > 0
        # Verify preferences were respected on returned products
        if passed:
            max_p = filters.get("max_price")
            mat = filters.get("material")
            in_stock = filters.get("in_stock")
            for p in resp.products:
                if max_p is not None and p.price_inr > int(max_p):
                    passed = False
                if mat and mat.lower() not in p.material.lower() and mat.lower() not in p.name.lower():
                    passed = False
                if in_stock and p.stock <= 0:
                    passed = False
        return passed, passed, None

    # product_discovery
    if filters.get("overview"):
        passed = resp.intent == "overview" and resp.grounding.verified and len(resp.products) > 0
        return passed, passed, None

    if filters.get("compare_ids"):
        passed = resp.intent == "comparison" and resp.grounding.verified and len(resp.grounding.cited_product_ids) >= 2
        return passed, passed, None

    passed = resp.intent == "product_discovery" and resp.grounding.verified and len(resp.products) > 0
    if passed:
        max_p = filters.get("max_price")
        min_p = filters.get("min_price")
        in_stock = filters.get("in_stock")
        for p in resp.products:
            if max_p is not None and p.price_inr > int(max_p):
                passed = False
            if min_p is not None and p.price_inr < int(min_p):
                passed = False
            if in_stock and p.stock <= 0:
                passed = False
    return passed, passed, None


def run_evaluation(
    assistant: TrustCartAssistant | None = None,
    questions_path: Path = TEST_QUESTIONS_PATH,
    output_path: Path = EVAL_RESULTS_PATH,
) -> EvalReport:
    if assistant is None:
        assistant, _, _ = build_assistant()

    questions: list[dict[str, Any]] = json.loads(questions_path.read_text(encoding="utf-8"))
    results: list[EvalCaseResult] = []
    cat_stats: dict[str, list[EvalCaseResult]] = {}

    for idx, item in enumerate(questions):
        sid = f"eval-{idx:04d}"
        query = item["query"]
        if isinstance(query, list):
            resp: ChatResponse | None = None
            total_lat = 0.0
            total_toks = 0
            for turn_idx, turn in enumerate(query):
                resp = assistant.handle_chat(
                    ChatRequest(session_id=sid, message=turn, reset=(turn_idx == 0))
                )
                total_lat += resp.latency_ms
                total_toks += resp.total_tokens
            assert resp is not None
            latency_ms = round(total_lat / len(query), 2)
            tokens = round(total_toks / len(query))
        else:
            resp = assistant.handle_chat(ChatRequest(session_id=sid, message=query, reset=True))
            latency_ms = resp.latency_ms
            tokens = resp.total_tokens

        passed, helpful, refusal_correct = _check_case(item, resp)

        # Audit final reply prices independently
        reply_prices = [
            int(m.replace(",", ""))
            for m in re.findall(r"₹\s*([\d,]+)", resp.reply)
            if m.replace(",", "").isdigit()
        ]
        valid_prod_prices = {p.price_inr for p in resp.products}
        hallucinated = resp.grounding.hallucinated_prices_blocked
        if resp.intent in {"product_discovery", "comparison"}:
            q_str = " ".join(query) if isinstance(query, list) else query
            from backend.retrieval.query_parser import normalize_text

            q_norm = normalize_text(q_str)
            for rp in reply_prices:
                if rp not in valid_prod_prices and str(rp) not in q_norm:
                    hallucinated += 1

        citations = resp.grounding.cited_product_ids + resp.grounding.cited_policy_sections
        case = EvalCaseResult(
            id=item["id"],
            category=item["category"],
            query=query,
            expected_behavior=item["expected_behavior"],
            observed_intent=resp.intent,
            passed=passed,
            grounded=resp.grounding.verified,
            helpful=helpful,
            refusal_correct=refusal_correct,
            hallucinated_prices=hallucinated,
            latency_ms=latency_ms,
            tokens=tokens,
            citations=citations,
            reply_preview=resp.reply[:220] + ("..." if len(resp.reply) > 220 else ""),
        )
        results.append(case)
        cat_stats.setdefault(item["category"], []).append(case)

    total = len(results)
    groundedness_score = round((sum(1 for r in results if r.grounded) / max(1, total)) * 100, 1)
    answer_helpfulness = round((sum(1 for r in results if r.helpful) / max(1, total)) * 100, 1)

    refusal_cases = [r for r in results if r.refusal_correct is not None]
    refusal_accuracy = round(
        (sum(1 for r in refusal_cases if r.refusal_correct) / max(1, len(refusal_cases))) * 100, 1
    )
    hallucinated_price_count = sum(r.hallucinated_prices for r in results)
    avg_latency = round(sum(r.latency_ms for r in results) / max(1, total), 2)
    avg_tokens = round(sum(r.tokens for r in results) / max(1, total), 1)

    breakdown: list[EvalCategoryBreakdown] = []
    for cat, items in cat_stats.items():
        breakdown.append(
            EvalCategoryBreakdown(
                category=cat,
                total=len(items),
                passed=sum(1 for i in items if i.passed),
                groundedness_rate=round((sum(1 for i in items if i.grounded) / len(items)) * 100, 1),
                avg_latency_ms=round(sum(i.latency_ms for i in items) / len(items), 2),
            )
        )

    # Pick representative sample cases across all categories + any failures
    failures = [r for r in results if not r.passed]
    representative: list[EvalCaseResult] = []
    for cat, items in cat_stats.items():
        representative.extend(items[:4])
    for f in failures[:10]:
        if f not in representative:
            representative.append(f)

    report = EvalReport(
        total_questions=total,
        groundedness_score=groundedness_score,
        answer_helpfulness=answer_helpfulness,
        refusal_accuracy=refusal_accuracy,
        hallucinated_price_count=hallucinated_price_count,
        avg_response_latency_ms=avg_latency,
        avg_tokens_per_query=avg_tokens,
        retrieval_backend=assistant.index.embedder.backend_name,
        llm_backend=assistant.llm.model_mode,
        evaluated_at=datetime.now(timezone.utc).isoformat(),
        category_breakdown=breakdown,
        sample_cases=representative[:30],
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    rep = run_evaluation()
    print(
        f"Evaluated {rep.total_questions} questions | "
        f"Groundedness: {rep.groundedness_score}% | "
        f"Helpfulness: {rep.answer_helpfulness}% | "
        f"Refusal Accuracy: {rep.refusal_accuracy}% | "
        f"Hallucinated Prices: {rep.hallucinated_price_count} | "
        f"Avg Latency: {rep.avg_response_latency_ms}ms | "
        f"Avg Tokens: {rep.avg_tokens_per_query}"
    )
