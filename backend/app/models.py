"""Pydantic schemas for TrustCart API, retrieval, validation, and evaluation."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field


class Product(BaseModel):
    id: str
    name: str
    category: str
    subcategory: str = ""
    brand: str = ""
    price_inr: int
    rating: float = 0.0
    review_count: int = 0
    stock: int = 0
    stock_status: str = "In Stock"
    color: str = ""
    material: str = ""
    sizes: list[str] = Field(default_factory=list)
    description: str = ""
    specs: dict[str, Any] = Field(default_factory=dict)
    image_url: str | None = None


class PolicySection(BaseModel):
    section_id: str
    title: str
    parent_section: str = ""
    content: str


class ProductListResponse(BaseModel):
    items: list[Product]
    total: int
    page: int
    page_size: int
    categories: list[str]
    price_min: int
    price_max: int


class ConversationPreferences(BaseModel):
    category: str | None = None
    subcategory: str | None = None
    max_price: int | None = None
    min_price: int | None = None
    min_rating: float | None = None
    in_stock_only: bool | None = None
    color: str | None = None
    material: str | None = None
    brand: str | None = None
    keywords: list[str] = Field(default_factory=list)


class ProductCitation(BaseModel):
    product_id: str
    name: str
    price_inr: int
    rating: float
    stock_status: str
    category: str


class PolicyCitation(BaseModel):
    section_id: str
    title: str
    excerpt: str


class GroundingStatus(BaseModel):
    verified: bool
    cited_product_ids: list[str] = Field(default_factory=list)
    cited_policy_sections: list[str] = Field(default_factory=list)
    unverified_claims: list[str] = Field(default_factory=list)
    hallucinated_prices_blocked: int = 0


class ChatRequest(BaseModel):
    session_id: str = "default"
    message: str
    reset: bool = False


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    intent: Literal["product_discovery", "clarification", "refusal", "policy", "comparison", "overview"]
    products: list[Product] = Field(default_factory=list)
    product_citations: list[ProductCitation] = Field(default_factory=list)
    policy_citations: list[PolicyCitation] = Field(default_factory=list)
    active_preferences: ConversationPreferences = Field(default_factory=ConversationPreferences)
    grounding: GroundingStatus
    latency_ms: float
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    model_mode: str


class EvalCategoryBreakdown(BaseModel):
    category: str
    total: int
    passed: int
    groundedness_rate: float
    avg_latency_ms: float


class EvalCaseResult(BaseModel):
    id: str
    category: str
    query: str | list[str]
    expected_behavior: str
    observed_intent: str
    passed: bool
    grounded: bool
    helpful: bool
    refusal_correct: bool | None = None
    hallucinated_prices: int = 0
    latency_ms: float
    tokens: int
    citations: list[str] = Field(default_factory=list)
    reply_preview: str = ""


class EvalReport(BaseModel):
    total_questions: int
    groundedness_score: float
    answer_helpfulness: float
    refusal_accuracy: float
    hallucinated_price_count: int
    avg_response_latency_ms: float
    avg_tokens_per_query: float
    retrieval_backend: str
    llm_backend: str
    evaluated_at: str
    category_breakdown: list[EvalCategoryBreakdown]
    sample_cases: list[EvalCaseResult]
