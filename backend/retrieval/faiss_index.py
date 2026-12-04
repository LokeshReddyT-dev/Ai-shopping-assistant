"""FAISS vector index + attribute/lexical hybrid search for TrustCart."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

import faiss
import numpy as np

from backend.app.models import ConversationPreferences, PolicySection, Product
from backend.retrieval.embedder import OfflineEmbedder
from backend.retrieval.query_parser import ParsedQuery

BENIGN_QUERY_MODIFIERS = {
    "portable", "minimalist", "waterproof", "resistant", "uv", "protection",
    "fast", "charging", "summer", "winter", "gym", "home", "daily", "office",
    "travel", "men", "women", "unisex", "gift", "cheapest", "expensive",
    "budget", "affordable", "premium", "luxury", "durable", "lightweight",
    "comfortable", "stylish", "modern", "classic", "new", "latest", "top",
    "rated", "rating", "reviews", "color", "colour", "size", "sizes", "type",
    "option", "options", "details", "spec", "specs", "info", "information",
    "available", "stock", "price", "cost", "buy", "order", "get", "pick",
    "ke", "ka", "ki", "hai", "kya", "rs", "inr", "under", "below", "above",
    "over", "or", "and", "with", "without", "blue", "one", "ones", "bag", "bags",
}


@dataclass
class ScoredProduct:
    product: Product
    score: float
    matched_tokens: int
    total_query_tokens: int


@dataclass
class ScoredPolicy:
    section: PolicySection
    score: float


def _tokenize(text: str) -> set[str]:
    raw = re.findall(r"[a-z0-9\-]+", text.lower())
    tokens: set[str] = set(raw)
    for tok in raw:
        if "-" in tok:
            tokens.update(part for part in tok.split("-") if part)
    return tokens


class TrustCartIndex:
    """Manages FAISS vector indices for products and policy sections."""

    def __init__(self, products: list[Product], policy_sections: list[PolicySection], embedder: OfflineEmbedder) -> None:
        self.products = products
        self.product_by_id: dict[str, Product] = {p.id.upper(): p for p in products}
        self.policy_sections = policy_sections
        self.embedder = embedder
        self.known_brands: set[str] = {p.brand for p in products if p.brand}
        self.known_categories: list[str] = sorted({p.category for p in products})

        # Build per-product searchable text & token sets
        self._product_texts: list[str] = []
        self._product_tokens: list[set[str]] = []
        self.catalogue_vocab: set[str] = set()

        for p in products:
            specs_str = " ".join(f"{k} {v}" for k, v in p.specs.items())
            sizes_str = " ".join(p.sizes)
            text = (
                f"{p.id} {p.name} {p.brand} {p.category} {p.subcategory} "
                f"{p.color} {p.material} {sizes_str} {p.stock_status} {p.description} {specs_str}"
            )
            self._product_texts.append(text)
            toks = _tokenize(text)
            self._product_tokens.append(toks)
            self.catalogue_vocab.update(toks)

        # Policy texts
        self._policy_texts: list[str] = [
            f"{s.section_id} {s.parent_section} {s.title} {s.content}" for s in policy_sections
        ]

        # Fit embedder on combined corpus and build FAISS indices
        combined_corpus = self._product_texts + self._policy_texts
        self.embedder.fit(combined_corpus)

        prod_vecs = self.embedder.encode(self._product_texts)
        self._prod_dim = prod_vecs.shape[1]
        self.product_index = faiss.IndexFlatIP(self._prod_dim)
        self.product_index.add(prod_vecs)

        if self._policy_texts:
            pol_vecs = self.embedder.encode(self._policy_texts)
            self.policy_index = faiss.IndexFlatIP(pol_vecs.shape[1])
            self.policy_index.add(pol_vecs)
        else:
            self.policy_index = None

    def has_unknown_entity_tokens(self, tokens: Iterable[str]) -> list[str]:
        """Return content tokens that do not exist anywhere in the catalogue vocabulary."""
        unknown: list[str] = []
        for tok in tokens:
            t = tok.lower()
            if t in BENIGN_QUERY_MODIFIERS or len(t) <= 1:
                continue
            # Also check singular/plural stem
            stem = t[:-1] if t.endswith("s") and len(t) > 3 else t
            if t not in self.catalogue_vocab and stem not in self.catalogue_vocab:
                unknown.append(tok)
        return unknown

    def search_policy(self, query: str, top_k: int = 3) -> list[ScoredPolicy]:
        if not self.policy_sections or self.policy_index is None:
            return []
        q_vec = self.embedder.encode([query])
        scores, indices = self.policy_index.search(q_vec, min(top_k, len(self.policy_sections)))

        q_tokens = _tokenize(query)
        results: list[ScoredPolicy] = []
        for sim, idx in zip(scores[0], indices[0]):
            if idx < 0:
                continue
            sec = self.policy_sections[int(idx)]
            title_tokens = _tokenize(f"{sec.title} {sec.parent_section}")
            sec_tokens = _tokenize(f"{sec.section_id} {sec.content}") | title_tokens
            overlap = len(q_tokens & sec_tokens)
            title_overlap = len(q_tokens & title_tokens)
            hybrid = float(sim) + 0.15 * overlap + 0.35 * title_overlap
            results.append(ScoredPolicy(section=sec, score=hybrid))

        all_scored: dict[str, ScoredPolicy] = {r.section.section_id: r for r in results}
        for sec in self.policy_sections:
            title_tokens = _tokenize(f"{sec.title} {sec.parent_section}")
            sec_tokens = _tokenize(f"{sec.section_id} {sec.content}") | title_tokens
            overlap = len(q_tokens & sec_tokens)
            title_overlap = len(q_tokens & title_tokens)
            if (overlap >= 2 or title_overlap >= 1) and sec.section_id not in all_scored:
                all_scored[sec.section_id] = ScoredPolicy(
                    section=sec, score=0.15 * overlap + 0.35 * title_overlap
                )

        ranked = sorted(all_scored.values(), key=lambda x: x.score, reverse=True)
        return ranked[:top_k]

    def _matches_filters(self, p: Product, prefs: ConversationPreferences) -> bool:
        if prefs.category and p.category.lower() != prefs.category.lower():
            return False
        if prefs.subcategory and p.subcategory.lower() != prefs.subcategory.lower():
            return False
        if prefs.max_price is not None and p.price_inr > prefs.max_price:
            return False
        if prefs.min_price is not None and p.price_inr < prefs.min_price:
            return False
        if prefs.min_rating is not None and p.rating < prefs.min_rating:
            return False
        if prefs.in_stock_only and p.stock <= 0:
            return False
        if prefs.color:
            c_low = prefs.color.lower()
            if c_low not in p.color.lower() and c_low not in p.name.lower():
                return False
        if prefs.material:
            m_low = prefs.material.lower()
            if m_low not in p.material.lower() and m_low not in p.name.lower() and m_low not in p.description.lower():
                return False
        if prefs.brand and p.brand.lower() != prefs.brand.lower():
            return False
        return True

    def search_products(
        self,
        parsed: ParsedQuery,
        prefs: ConversationPreferences,
        top_k: int = 10,
    ) -> list[ScoredProduct]:
        # Direct ID lookup
        if parsed.product_ids:
            direct: list[ScoredProduct] = []
            for pid in parsed.product_ids:
                prod = self.product_by_id.get(pid.upper())
                if prod:
                    direct.append(ScoredProduct(product=prod, score=10.0, matched_tokens=1, total_query_tokens=1))
            if direct:
                return direct

        # Construct semantic search text combining query & active preferences
        search_terms = [parsed.normalized_query]
        if prefs.category:
            search_terms.append(prefs.category)
        if prefs.subcategory:
            search_terms.append(prefs.subcategory)
        if prefs.material:
            search_terms.append(prefs.material)
        if prefs.color:
            search_terms.append(prefs.color)
        if prefs.keywords:
            search_terms.extend(prefs.keywords)

        query_text = " ".join(search_terms)
        q_vec = self.embedder.encode([query_text])

        # Retrieve broad FAISS candidate pool then apply metadata filters + hybrid reranking
        pool_k = min(800, len(self.products))
        sims, idxs = self.product_index.search(q_vec, pool_k)

        query_tokens = [t for t in parsed.content_tokens if t not in BENIGN_QUERY_MODIFIERS]
        candidates: list[ScoredProduct] = []
        seen_ids: set[str] = set()

        def score_product(idx: int, vec_sim: float) -> None:
            p = self.products[idx]
            if p.id in seen_ids:
                return
            if not self._matches_filters(p, prefs):
                return
            seen_ids.add(p.id)
            p_toks = self._product_tokens[idx]
            matched = 0
            for qt in query_tokens:
                stem = qt[:-1] if qt.endswith("s") and len(qt) > 3 else qt
                if qt in p_toks or stem in p_toks:
                    matched += 1
            # Strong lexical + attribute boost on top of FAISS cosine similarity
            lex_ratio = matched / max(1, len(query_tokens))
            rating_bonus = (p.rating / 5.0) * 0.12
            stock_bonus = 0.08 if p.stock > 0 else 0.0
            hybrid_score = float(vec_sim) + (1.4 * lex_ratio) + rating_bonus + stock_bonus
            candidates.append(
                ScoredProduct(
                    product=p,
                    score=hybrid_score,
                    matched_tokens=matched,
                    total_query_tokens=len(query_tokens),
                )
            )

        for sim, idx in zip(sims[0], idxs[0]):
            if idx >= 0:
                score_product(int(idx), float(sim))

        # Ensure exact filter matches outside top-800 FAISS pool are never missed
        if len(candidates) < top_k:
            for idx, p in enumerate(self.products):
                if p.id not in seen_ids and self._matches_filters(p, prefs):
                    score_product(idx, 0.25)
                    if len(candidates) >= 200:
                        break

        candidates.sort(key=lambda c: (c.matched_tokens, c.score, c.product.rating), reverse=True)
        return candidates[:top_k]

    def count_matching_products(self, prefs: ConversationPreferences) -> int:
        return sum(1 for p in self.products if self._matches_filters(p, prefs))
