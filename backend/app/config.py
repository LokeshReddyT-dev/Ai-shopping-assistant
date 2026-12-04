"""Pluggable configuration for TrustCart backend, data paths, and offline models."""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("TRUSTCART_DATA_DIR", BASE_DIR / "data"))
MODELS_DIR = Path(os.getenv("TRUSTCART_MODELS_DIR", BASE_DIR / "models"))


def _resolve_catalogue_path() -> Path:
    env_path = os.getenv("TRUSTCART_CATALOGUE_PATH")
    if env_path:
        return Path(env_path)
    for candidate in ("products.json", "catalogue.json", "products.csv", "catalogue.csv"):
        p = DATA_DIR / candidate
        if p.exists():
            return p
    return DATA_DIR / "products.json"


def _resolve_policy_path() -> Path:
    env_path = os.getenv("TRUSTCART_POLICY_PATH")
    if env_path:
        return Path(env_path)
    for candidate in ("policy.md", "policy.txt", "store_policy.md", "store_policy.txt"):
        p = DATA_DIR / candidate
        if p.exists():
            return p
    return DATA_DIR / "policy.md"


CATALOGUE_PATH = _resolve_catalogue_path()
POLICY_PATH = _resolve_policy_path()
TEST_QUESTIONS_PATH = Path(os.getenv("TRUSTCART_TEST_QUESTIONS_PATH", DATA_DIR / "test_questions.json"))
EVAL_RESULTS_PATH = Path(os.getenv("TRUSTCART_EVAL_RESULTS_PATH", DATA_DIR / "eval_results.json"))
FAISS_INDEX_DIR = Path(os.getenv("TRUSTCART_FAISS_DIR", DATA_DIR / "faiss_cache"))

EMBEDDING_MODEL_PATH = os.getenv("TRUSTCART_EMBEDDING_MODEL", str(MODELS_DIR / "embedding"))
INSTRUCT_MODEL_PATH = os.getenv("TRUSTCART_INSTRUCT_MODEL", str(MODELS_DIR / "instruct"))

REFUSAL_MESSAGE = "I couldn't find this product in our catalogue. I don't want to provide inaccurate information."
WELCOME_MESSAGE = (
    "Hello! I'm TrustCart AI. I can help you discover products, compare prices, "
    "and answer shopping questions using verified catalogue information."
)
