"""TrustCart AI conversational shopping assistant with multi-turn memory, clarification, and strict grounding."""

from __future__ import annotations

import time
from dataclasses import dataclass, field

from backend.ai.llm_engine import OfflineInstructEngine, estimate_tokens
from backend.app.config import REFUSAL_MESSAGE
from backend.app.models import (
    ChatRequest,
    ChatResponse,
    ConversationPreferences,
    GroundingStatus,
    PolicyCitation,
    PolicySection,
    Product,
    ProductCitation,
)
from backend.retrieval.faiss_index import TrustCartIndex
from backend.retrieval.query_parser import merge_preferences, parse_query
from backend.validation.grounding import validate_response


@dataclass
class SessionState:
    preferences: ConversationPreferences = field(default_factory=ConversationPreferences)
    last_products: list[Product] = field(default_factory=list)
    history: list[dict[str, str]] = field(default_factory=list)


class TrustCartAssistant:
    """Orchestrates retrieval, preference memory, clarification, refusal, policy QA, and validation."""

    def __init__(self, index: TrustCartIndex, llm: OfflineInstructEngine) -> None:
        self.index = index
        self.llm = llm
        self.sessions: dict[str, SessionState] = {}

    def _get_session(self, session_id: str, reset: bool = False) -> SessionState:
        if reset or session_id not in self.sessions:
            self.sessions[session_id] = SessionState()
        return self.sessions[session_id]

    def clear_session(self, session_id: str) -> None:
        self.sessions[session_id] = SessionState()

    def _category_stats(self) -> dict[str, tuple[int, int, int]]:
        stats: dict[str, list[int]] = {}
        for p in self.index.products:
            stats.setdefault(p.category, []).append(p.price_inr)
        return {cat: (len(prices), min(prices), max(prices)) for cat, prices in stats.items()}

    def handle_chat(self, req: ChatRequest) -> ChatResponse:
        t0 = time.perf_counter()
        session = self._get_session(req.session_id, reset=req.reset)
        user_msg = req.message.strip()

        if not user_msg:
            elapsed = round((time.perf_counter() - t0) * 1000, 2)
            return ChatResponse(
                session_id=req.session_id,
                reply="Please enter a shopping question, product request, or policy query.",
                intent="overview",
                active_preferences=session.preferences,
                grounding=GroundingStatus(verified=True),
                latency_ms=elapsed,
                prompt_tokens=1,
                completion_tokens=12,
                total_tokens=13,
                model_mode=self.llm.model_mode,
            )

        parsed = parse_query(user_msg, known_brands=self.index.known_brands)
        allowed_amounts: set[int] = set()
        if parsed.max_price is not None:
            allowed_amounts.add(parsed.max_price)
        if parsed.min_price is not None:
            allowed_amounts.add(parsed.min_price)

        intent: str = "product_discovery"
        retrieved_products: list[Product] = []
        retrieved_policies: list[PolicySection] = []

        # 1. Policy Assistant
        if parsed.is_policy_query:
            intent = "policy"
            scored_pols = self.index.search_policy(parsed.normalized_query, top_k=2)
            retrieved_policies = [sp.section for sp in scored_pols]
            gen = self.llm.synthesize_policy(user_msg, retrieved_policies)

        # 2. Catalogue Overview
        elif parsed.is_overview:
            intent = "overview"
            stats = self._category_stats()
            for _, min_p, max_p in stats.values():
                allowed_amounts.add(min_p)
                allowed_amounts.add(max_p)
            featured = [
                p for pid in ("TC-10001", "TC-10004", "TC-10008", "TC-10010")
                if (p := self.index.product_by_id.get(pid)) is not None
            ] or self.index.products[:4]
            retrieved_products = featured
            gen = self.llm.synthesize_overview(user_msg, stats, featured)

        # 3. Direct Comparison
        elif parsed.is_comparison:
            intent = "comparison"
            if parsed.product_ids:
                retrieved_products = [
                    p for pid in parsed.product_ids if (p := self.index.product_by_id.get(pid)) is not None
                ]
            else:
                # Compare top candidates from current query or last session products
                temp_prefs = ConversationPreferences(
                    category=parsed.category,
                    subcategory=parsed.subcategory,
                    color=parsed.color,
                    material=parsed.material,
                    max_price=parsed.max_price,
                )
                scored = self.index.search_products(parsed, temp_prefs, top_k=3)
                retrieved_products = [s.product for s in scored] or session.last_products[:3]

            if len(retrieved_products) < 1:
                intent = "refusal"
                gen = self.llm.synthesize_products(user_msg, [], session.preferences, 0)
            else:
                gen = self.llm.synthesize_comparison(user_msg, retrieved_products)

        else:
            # 4. Product Discovery / Clarification / Refusal / Multi-turn
            unknown_tokens = self.index.has_unknown_entity_tokens(parsed.content_tokens)
            if unknown_tokens and not parsed.product_ids:
                intent = "refusal"
                toks = estimate_tokens(user_msg)
                gen = self.llm.synthesize_products(user_msg, [], session.preferences, 0)
                gen.prompt_tokens = toks
                gen.completion_tokens = estimate_tokens(REFUSAL_MESSAGE)
            else:
                # Check if user is clarifying a specific product from previous turn by name tokens
                updated_prefs, _ = merge_preferences(session.preferences, parsed)
                if updated_prefs.max_price is not None:
                    allowed_amounts.add(updated_prefs.max_price)
                if updated_prefs.min_price is not None:
                    allowed_amounts.add(updated_prefs.min_price)

                scored = self.index.search_products(parsed, updated_prefs, top_k=6)

                # Verify that matched candidates actually cover core query entity tokens
                if scored and parsed.content_tokens and not parsed.product_ids:
                    top_hit = scored[0]
                    non_mod_tokens = [
                        t for t in parsed.content_tokens
                        if len(t) > 2 and t not in {"blue", "cotton", "running", "shoes", "shirt", "t-shirt"}
                    ]
                    if non_mod_tokens and top_hit.matched_tokens == 0 and top_hit.score < 0.35:
                        scored = []

                if not scored:
                    intent = "refusal"
                    gen = self.llm.synthesize_products(user_msg, [], updated_prefs, 0)
                else:
                    session.preferences = updated_prefs
                    retrieved_products = [s.product for s in scored]
                    session.last_products = retrieved_products

                    # Smart Clarification when ambiguous singular product lookup matches multiple distinct products
                    if parsed.is_specific_lookup and not parsed.product_ids and len(retrieved_products) >= 2:
                        intent = "clarification"
                        gen = self.llm.synthesize_clarification(user_msg, retrieved_products[:5])
                    else:
                        intent = "product_discovery"
                        total_matches = self.index.count_matching_products(updated_prefs)
                        gen = self.llm.synthesize_products(
                            user_msg,
                            retrieved_products[:5],
                            updated_prefs,
                            max(total_matches, len(retrieved_products)),
                        )

        # Strict Grounding Validation Layer
        if intent in {"refusal", "clarification"}:
            # Refusal and clarification responses are verified directly
            validated_reply = gen.text
            grounding = GroundingStatus(
                verified=True,
                cited_product_ids=[p.id for p in retrieved_products[:5]] if intent == "clarification" else [],
                cited_policy_sections=[],
                unverified_claims=[],
                hallucinated_prices_blocked=0,
            )
        else:
            validated_reply, grounding = validate_response(
                reply=gen.text,
                intent=intent,
                retrieved_products=retrieved_products,
                retrieved_policies=retrieved_policies,
                allowed_query_amounts=allowed_amounts,
            )
            if not grounding.verified:
                intent = "refusal"

        session.history.append({"role": "user", "content": user_msg})
        session.history.append({"role": "assistant", "content": validated_reply})

        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        total_tokens = gen.prompt_tokens + gen.completion_tokens

        product_citations = [
            ProductCitation(
                product_id=p.id,
                name=p.name,
                price_inr=p.price_inr,
                rating=p.rating,
                stock_status=p.stock_status,
                category=p.category,
            )
            for p in retrieved_products[:5]
        ]
        policy_citations = [
            PolicyCitation(
                section_id=s.section_id,
                title=s.title,
                excerpt=s.content[:220] + ("..." if len(s.content) > 220 else ""),
            )
            for s in retrieved_policies
        ]

        return ChatResponse(
            session_id=req.session_id,
            reply=validated_reply,
            intent=intent,  # type: ignore[arg-type]
            products=retrieved_products[:5],
            product_citations=product_citations,
            policy_citations=policy_citations,
            active_preferences=session.preferences,
            grounding=grounding,
            latency_ms=elapsed_ms,
            prompt_tokens=gen.prompt_tokens,
            completion_tokens=gen.completion_tokens,
            total_tokens=total_tokens,
            model_mode=gen.model_mode,
        )
