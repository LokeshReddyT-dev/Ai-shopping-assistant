"""Pluggable offline instruct model wrapper + deterministic grounded synthesizer."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from backend.app.config import REFUSAL_MESSAGE
from backend.app.models import ConversationPreferences, PolicySection, Product


def estimate_tokens(text: str) -> int:
    """Deterministic subword-like token estimate (~1.3 tokens/word)."""
    words = len(text.split())
    return max(1, int(round(words * 1.3)))


@dataclass
class GenerationResult:
    text: str
    prompt_tokens: int
    completion_tokens: int
    model_mode: str


class OfflineInstructEngine:
    """Uses a local HuggingFace instruct model if present, else a zero-hallucination grounded synthesizer."""

    def __init__(self, model_path: str | Path | None = None) -> None:
        self.model_path = Path(model_path) if model_path else None
        self._tokenizer = None
        self._model = None
        self.model_mode = "Grounded Deterministic Synthesizer (Offline)"

        if self.model_path and self.model_path.exists():
            try:
                from transformers import AutoModelForCausalLM, AutoTokenizer  # type: ignore

                self._tokenizer = AutoTokenizer.from_pretrained(str(self.model_path), local_files_only=True)
                self._model = AutoModelForCausalLM.from_pretrained(str(self.model_path), local_files_only=True)
                self.model_mode = f"Local Instruct LLM ({self.model_path.name})"
            except Exception:
                self._tokenizer = None
                self._model = None

    def _generate_with_local_llm(self, system_prompt: str, user_prompt: str, context: str) -> GenerationResult | None:
        if self._model is None or self._tokenizer is None:
            return None
        try:
            prompt = (
                f"<|system|>\n{system_prompt}\n\nVerified Context:\n{context}\n"
                f"<|user|>\n{user_prompt}\n<|assistant|>\n"
            )
            inputs = self._tokenizer(prompt, return_tensors="pt", truncation=True, max_length=1536)
            prompt_tokens = int(inputs["input_ids"].shape[1])
            outputs = self._model.generate(
                **inputs,
                max_new_tokens=220,
                do_sample=False,
                temperature=0.0,
            )
            new_tokens = outputs[0][prompt_tokens:]
            reply = self._tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
            return GenerationResult(
                text=reply,
                prompt_tokens=prompt_tokens,
                completion_tokens=int(len(new_tokens)),
                model_mode=self.model_mode,
            )
        except Exception:
            return None

    def synthesize_products(
        self,
        user_query: str,
        products: list[Product],
        prefs: ConversationPreferences,
        total_matches: int,
    ) -> GenerationResult:
        if not products:
            prompt_toks = estimate_tokens(user_query)
            return GenerationResult(
                text=REFUSAL_MESSAGE,
                prompt_tokens=prompt_toks,
                completion_tokens=estimate_tokens(REFUSAL_MESSAGE),
                model_mode=self.model_mode,
            )

        context_lines = [
            f"[{p.id}] {p.name} | Category: {p.category} ({p.subcategory}) | Price: ₹{p.price_inr:,} | "
            f"Rating: {p.rating}★ ({p.review_count} reviews) | Stock: {p.stock_status} ({p.stock} units) | "
            f"Color: {p.color} | Material: {p.material}"
            for p in products
        ]
        context = "\n".join(context_lines)

        if self._model is not None:
            llm_res = self._generate_with_local_llm(
                "You are TrustCart AI. Only state facts present in Verified Context. Always cite Product IDs like TC-10001 and exact ₹ prices.",
                user_query,
                context,
            )
            if llm_res and llm_res.text:
                return llm_res

        pref_parts: list[str] = []
        if prefs.category:
            pref_parts.append(prefs.category)
        if prefs.subcategory and prefs.subcategory != prefs.category:
            pref_parts.append(prefs.subcategory)
        if prefs.material:
            pref_parts.append(f"{prefs.material} material")
        if prefs.color:
            pref_parts.append(f"{prefs.color} color")
        if prefs.max_price is not None:
            pref_parts.append(f"under ₹{prefs.max_price:,}")
        if prefs.min_price is not None:
            pref_parts.append(f"above ₹{prefs.min_price:,}")
        if prefs.min_rating is not None:
            pref_parts.append(f"rated {prefs.min_rating}★+")
        if prefs.in_stock_only:
            pref_parts.append("in stock")

        header = (
            f"Here are the top verified matches ({total_matches} total in catalogue"
            + (f" matching {', '.join(pref_parts)}" if pref_parts else "")
            + "):"
        )

        bullet_lines: list[str] = []
        for p in products[:5]:
            stock_note = f"{p.stock_status} ({p.stock} left)" if p.stock > 0 else "Out of Stock"
            bullet_lines.append(
                f"• **{p.name}** (`{p.id}`) — **₹{p.price_inr:,}** · {p.rating}★ · {stock_note} · "
                f"{p.material}, {p.color}"
            )

        reply = header + "\n\n" + "\n".join(bullet_lines)
        reply += "\n\nAsk me to compare any Product IDs or refine by budget, material, or availability."

        prompt_toks = estimate_tokens(user_query + " " + context)
        comp_toks = estimate_tokens(reply)
        return GenerationResult(
            text=reply,
            prompt_tokens=prompt_toks,
            completion_tokens=comp_toks,
            model_mode=self.model_mode,
        )

    def synthesize_clarification(self, user_query: str, candidates: list[Product]) -> GenerationResult:
        lines = [
            f"I found **{len(candidates)} verified products** in our catalogue that could match your question. "
            "Could you clarify which specific product you mean?\n"
        ]
        for idx, p in enumerate(candidates[:5], start=1):
            lines.append(f"{idx}. **{p.name}** (`{p.id}`) — {p.brand} · {p.color} · {p.stock_status}")
        lines.append("\nReply with the product name or Product ID (for example, `TC-10001`), and I'll share its exact verified price and details.")
        reply = "\n".join(lines)
        return GenerationResult(
            text=reply,
            prompt_tokens=estimate_tokens(user_query + " " + " ".join(p.id for p in candidates)),
            completion_tokens=estimate_tokens(reply),
            model_mode=self.model_mode,
        )

    def synthesize_comparison(self, user_query: str, products: list[Product]) -> GenerationResult:
        lines = ["Here is a verified side-by-side comparison from our catalogue:\n"]
        for p in products[:4]:
            specs_summary = ", ".join(f"{k}: {v}" for k, v in list(p.specs.items())[:3])
            lines.append(
                f"• **{p.name}** (`{p.id}`)\n"
                f"  Price: **₹{p.price_inr:,}** | Rating: {p.rating}★ ({p.review_count} reviews) | "
                f"Stock: {p.stock_status} ({p.stock} units)\n"
                f"  Attributes: {p.brand}, {p.material}, {p.color}"
                + (f" | {specs_summary}" if specs_summary else "")
            )
        reply = "\n".join(lines)
        return GenerationResult(
            text=reply,
            prompt_tokens=estimate_tokens(user_query + " " + reply),
            completion_tokens=estimate_tokens(reply),
            model_mode=self.model_mode,
        )

    def synthesize_policy(self, user_query: str, sections: list[PolicySection]) -> GenerationResult:
        if not sections:
            return GenerationResult(
                text=REFUSAL_MESSAGE,
                prompt_tokens=estimate_tokens(user_query),
                completion_tokens=estimate_tokens(REFUSAL_MESSAGE),
                model_mode=self.model_mode,
            )

        context = "\n\n".join(f"[{s.section_id}: {s.title}]\n{s.content}" for s in sections)
        if self._model is not None:
            llm_res = self._generate_with_local_llm(
                "You are TrustCart AI. Answer strictly using the verified policy sections below and cite each Section ID.",
                user_query,
                context,
            )
            if llm_res and llm_res.text:
                return llm_res

        primary = sections[0]
        parts = [f"According to **{primary.section_id}: {primary.title}**:\n\n{primary.content}"]
        for extra in sections[1:2]:
            parts.append(f"\nRelated guidance (**{extra.section_id}: {extra.title}**):\n{extra.content}")
        reply = "\n".join(parts)
        return GenerationResult(
            text=reply,
            prompt_tokens=estimate_tokens(user_query + " " + context),
            completion_tokens=estimate_tokens(reply),
            model_mode=self.model_mode,
        )

    def synthesize_overview(
        self,
        user_query: str,
        category_counts: dict[str, tuple[int, int, int]],
        featured: list[Product],
    ) -> GenerationResult:
        total = sum(v[0] for v in category_counts.values())
        lines = [
            f"TrustCart's verified catalogue currently includes **{total:,} products** across {len(category_counts)} categories:\n"
        ]
        for cat, (cnt, min_p, max_p) in sorted(category_counts.items()):
            lines.append(f"• **{cat}**: {cnt:,} products (₹{min_p:,} – ₹{max_p:,})")
        lines.append("\n**Featured Verified Products:**")
        for p in featured[:4]:
            lines.append(f"• **{p.name}** (`{p.id}`) — **₹{p.price_inr:,}** · {p.rating}★ · {p.stock_status}")
        lines.append("\nTell me a category, budget, or product attribute to filter our verified catalogue.")
        reply = "\n".join(lines)
        return GenerationResult(
            text=reply,
            prompt_tokens=estimate_tokens(user_query),
            completion_tokens=estimate_tokens(reply),
            model_mode=self.model_mode,
        )
