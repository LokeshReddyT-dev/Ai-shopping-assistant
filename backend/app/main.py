"""FastAPI application for TrustCart AI Shopping Assistant."""

from __future__ import annotations

import json
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from backend.ai.assistant import TrustCartAssistant
from backend.ai.llm_engine import OfflineInstructEngine
from backend.app.config import (
    CATALOGUE_PATH,
    EMBEDDING_MODEL_PATH,
    EVAL_RESULTS_PATH,
    INSTRUCT_MODEL_PATH,
    POLICY_PATH,
    WELCOME_MESSAGE,
)
from backend.app.data_loader import load_policy_sections, load_products
from backend.app.models import (
    ChatRequest,
    ChatResponse,
    EvalReport,
    PolicySection,
    Product,
    ProductListResponse,
)
from backend.evaluation.evaluate import run_evaluation
from backend.retrieval.embedder import OfflineEmbedder
from backend.retrieval.faiss_index import TrustCartIndex

_state: dict[str, object] = {}


@asynccontextmanager
async def lifespan(_: FastAPI):
    products = load_products(CATALOGUE_PATH)
    policies = load_policy_sections(POLICY_PATH)
    embedder = OfflineEmbedder(EMBEDDING_MODEL_PATH)
    index = TrustCartIndex(products, policies, embedder)
    llm = OfflineInstructEngine(INSTRUCT_MODEL_PATH)
    assistant = TrustCartAssistant(index, llm)

    _state["products"] = products
    _state["policies"] = policies
    _state["index"] = index
    _state["assistant"] = assistant
    yield


app = FastAPI(
    title="TrustCart AI Shopping Assistant API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _get_index() -> TrustCartIndex:
    return _state["index"]  # type: ignore[return-value]


def _get_assistant() -> TrustCartAssistant:
    return _state["assistant"]  # type: ignore[return-value]


@app.get("/api/health")
def health() -> dict[str, object]:
    index = _get_index()
    assistant = _get_assistant()
    return {
        "status": "ok",
        "products_loaded": len(index.products),
        "policy_sections_loaded": len(index.policy_sections),
        "retrieval_backend": index.embedder.backend_name,
        "llm_backend": assistant.llm.model_mode,
        "welcome_message": WELCOME_MESSAGE,
    }


@app.get("/api/products", response_model=ProductListResponse)
def list_products(
    q: str = Query(default="", description="Search keyword"),
    category: str = Query(default="", description="Filter by category"),
    min_price: int | None = Query(default=None, ge=0),
    max_price: int | None = Query(default=None, ge=0),
    min_rating: float | None = Query(default=None, ge=0, le=5),
    availability: Literal["all", "in_stock", "low_stock", "out_of_stock"] = Query(default="all"),
    sort: Literal["relevance", "price_asc", "price_desc", "rating_desc"] = Query(default="rating_desc"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=60),
) -> ProductListResponse:
    index = _get_index()
    all_prods = index.products
    categories = index.known_categories
    global_min = min((p.price_inr for p in all_prods), default=0)
    global_max = max((p.price_inr for p in all_prods), default=50000)

    filtered: list[Product] = []
    q_low = q.strip().lower()

    for p in all_prods:
        if category and category != "All" and p.category.lower() != category.lower():
            continue
        if min_price is not None and p.price_inr < min_price:
            continue
        if max_price is not None and p.price_inr > max_price:
            continue
        if min_rating is not None and p.rating < min_rating:
            continue
        if availability == "in_stock" and p.stock <= 0:
            continue
        if availability == "low_stock" and p.stock_status != "Low Stock":
            continue
        if availability == "out_of_stock" and p.stock > 0:
            continue
        if q_low:
            haystack = f"{p.id} {p.name} {p.brand} {p.category} {p.subcategory} {p.color} {p.material}".lower()
            if not all(tok in haystack for tok in q_low.split()):
                continue
        filtered.append(p)

    if sort == "price_asc":
        filtered.sort(key=lambda p: p.price_inr)
    elif sort == "price_desc":
        filtered.sort(key=lambda p: p.price_inr, reverse=True)
    elif sort == "rating_desc":
        filtered.sort(key=lambda p: (p.rating, p.review_count), reverse=True)

    total = len(filtered)
    start = (page - 1) * page_size
    end = start + page_size
    return ProductListResponse(
        items=filtered[start:end],
        total=total,
        page=page,
        page_size=page_size,
        categories=categories,
        price_min=global_min,
        price_max=global_max,
    )


@app.get("/api/products/{product_id}", response_model=Product)
def get_product(product_id: str) -> Product:
    index = _get_index()
    prod = index.product_by_id.get(product_id.upper())
    if not prod:
        raise HTTPException(status_code=404, detail="Product not found in verified catalogue")
    return prod


@app.get("/api/policy", response_model=list[PolicySection])
def get_policy() -> list[PolicySection]:
    return _get_index().policy_sections


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest) -> ChatResponse:
    return _get_assistant().handle_chat(req)


@app.post("/api/chat/reset")
def reset_chat(session_id: str = "default") -> dict[str, str]:
    _get_assistant().clear_session(session_id)
    return {"status": "reset", "session_id": session_id}


@app.get("/api/evaluate", response_model=EvalReport)
def get_evaluation() -> EvalReport:
    if EVAL_RESULTS_PATH.exists():
        data = json.loads(EVAL_RESULTS_PATH.read_text(encoding="utf-8"))
        return EvalReport(**data)
    return run_evaluation(_get_assistant())


@app.post("/api/evaluate/run", response_model=EvalReport)
def trigger_evaluation() -> EvalReport:
    return run_evaluation(_get_assistant())
