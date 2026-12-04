"""Pluggable catalogue (JSON/CSV) and policy document loader for TrustCart."""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any

from backend.app.models import PolicySection, Product


def _parse_int(value: Any, default: int = 0) -> int:
    if value is None or value == "":
        return default
    if isinstance(value, (int, float)):
        return int(round(value))
    digits = re.sub(r"[^\d.]", "", str(value))
    return int(round(float(digits))) if digits else default


def _parse_float(value: Any, default: float = 0.0) -> float:
    if value is None or value == "":
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        m = re.search(r"\d+(\.\d+)?", str(value))
        return float(m.group(0)) if m else default


def _normalize_product(raw: dict[str, Any], idx: int) -> Product:
    pid = str(raw.get("id") or raw.get("product_id") or raw.get("sku") or f"TC-{10000 + idx}").strip()
    name = str(raw.get("name") or raw.get("title") or raw.get("product_name") or f"Product {pid}").strip()
    category = str(raw.get("category") or raw.get("department") or "General").strip()
    subcategory = str(raw.get("subcategory") or raw.get("sub_category") or raw.get("type") or "").strip()
    brand = str(raw.get("brand") or raw.get("manufacturer") or "").strip()
    price_inr = _parse_int(raw.get("price_inr") or raw.get("price") or raw.get("mrp"), 0)
    rating = round(_parse_float(raw.get("rating") or raw.get("avg_rating"), 0.0), 1)
    review_count = _parse_int(raw.get("review_count") or raw.get("reviews"), 0)

    stock_raw = raw.get("stock") if raw.get("stock") is not None else raw.get("stock_quantity")
    stock = _parse_int(stock_raw, 10 if str(raw.get("stock_status", "")).lower() != "out of stock" else 0)
    stock_status = str(raw.get("stock_status") or "").strip()
    if not stock_status:
        if stock <= 0:
            stock_status = "Out of Stock"
        elif stock <= 5:
            stock_status = "Low Stock"
        else:
            stock_status = "In Stock"

    color = str(raw.get("color") or raw.get("colour") or "").strip()
    material = str(raw.get("material") or raw.get("fabric") or "").strip()

    sizes_raw = raw.get("sizes") or []
    if isinstance(sizes_raw, str):
        sizes = [s.strip() for s in sizes_raw.split(",") if s.strip()]
    else:
        sizes = [str(s).strip() for s in sizes_raw]

    specs_raw = raw.get("specs") or {}
    if isinstance(specs_raw, str):
        try:
            specs = json.loads(specs_raw)
        except json.JSONDecodeError:
            specs = {"Details": specs_raw}
    elif isinstance(specs_raw, dict):
        specs = specs_raw
    else:
        specs = {}

    description = str(raw.get("description") or raw.get("summary") or "").strip()
    image_url = raw.get("image_url") or raw.get("image") or None
    if image_url == "":
        image_url = None

    return Product(
        id=pid,
        name=name,
        category=category,
        subcategory=subcategory,
        brand=brand,
        price_inr=price_inr,
        rating=rating,
        review_count=review_count,
        stock=stock,
        stock_status=stock_status,
        color=color,
        material=material,
        sizes=sizes,
        description=description,
        specs=specs,
        image_url=image_url,
    )


def load_products(path: Path) -> list[Product]:
    """Load product catalogue from JSON or CSV, normalizing schemas safely."""
    if not path.exists():
        raise FileNotFoundError(f"Catalogue file not found at {path}")

    suffix = path.suffix.lower()
    raw_items: list[dict[str, Any]] = []
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and "products" in data:
            raw_items = data["products"]
        elif isinstance(data, list):
            raw_items = data
        else:
            raise ValueError(f"Unsupported JSON catalogue structure in {path}")
    elif suffix == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            raw_items = [dict(row) for row in reader]
    else:
        raise ValueError(f"Unsupported catalogue format: {suffix}. Expected .json or .csv")

    return [_normalize_product(item, idx + 1) for idx, item in enumerate(raw_items)]


def load_policy_sections(path: Path) -> list[PolicySection]:
    """Parse Markdown or plain-text policy document into citable PolicySection chunks."""
    if not path.exists():
        raise FileNotFoundError(f"Policy file not found at {path}")

    text = path.read_text(encoding="utf-8")
    sections: list[PolicySection] = []
    current_parent = ""
    current_id: str | None = None
    current_title = ""
    buffer: list[str] = []

    def flush() -> None:
        if current_id and buffer:
            content = "\n".join(buffer).strip()
            if content:
                sections.append(
                    PolicySection(
                        section_id=current_id,
                        title=current_title,
                        parent_section=current_parent,
                        content=content,
                    )
                )

    for line in text.splitlines():
        stripped = line.strip()
        h2_match = re.match(r"^##\s+(?:Section\s+(\d+)\s*:\s*)?(.+)$", stripped, re.IGNORECASE)
        h3_match = re.match(r"^###\s+(?:(Section\s+\d+\.\d+)\s*:\s*)?(.+)$", stripped, re.IGNORECASE)

        if h3_match:
            flush()
            buffer = []
            sec_tag = h3_match.group(1)
            title = h3_match.group(2).strip()
            current_id = sec_tag if sec_tag else f"Section {len(sections) + 1}"
            current_title = title
        elif h2_match:
            flush()
            buffer = []
            current_id = None
            current_parent = h2_match.group(2).strip()
        else:
            if current_id:
                buffer.append(line)

    flush()

    # Fallback if a custom plain-text policy file has no ### headings
    if not sections and text.strip():
        paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
        for idx, para in enumerate(paragraphs, start=1):
            first_line = para.splitlines()[0][:60]
            sections.append(
                PolicySection(
                    section_id=f"Section {idx}.1",
                    title=first_line,
                    parent_section="Store Policy",
                    content=para,
                )
            )

    return sections
