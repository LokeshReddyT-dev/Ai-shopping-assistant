"""Natural-language, ungrammatical, and code-mixed query parser + preference memory."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from backend.app.models import ConversationPreferences

CODE_MIX_MAP: dict[str, str] = {
    "dikhao": "show",
    "dikha": "show",
    "batao": "tell",
    "kya": "what",
    "hai": "is",
    "ka": "of",
    "ke": "of",
    "ki": "of",
    "niche": "under",
    "neeche": "under",
    "kam": "under",
    "sasta": "cheap under",
    "chahiye": "want",
    "kitne": "how many",
    "kitna": "how much",
    "din": "days",
    "rupees": "rs",
    "mila": "received",
    "toh": "then",
    "karu": "do",
    "lagta": "applies",
    "milti": "available",
    "pe": "on",
    "liye": "for",
    "tshirt": "t-shirt",
    "tshirts": "t-shirts",
    "tees": "t-shirts",
    "tee": "t-shirt",
    "earphone": "earbuds",
    "earphones": "earbuds",
    "headphones": "earbuds",
    "shoes": "shoes",
    "shoe": "shoes",
    "joota": "shoes",
    "joote": "shoes",
}

POLICY_KEYWORDS = {
    "return", "returns", "refund", "refunds", "exchange", "exchanges",
    "shipping", "delivery", "free delivery", "cod", "cash on delivery", "express", "track", "tracking",
    "warranty", "guarantee", "damaged", "defective", "missing", "broken",
    "policy", "privacy", "gst", "non-returnable", "non returnable",
    "estimate prices", "verify its answers", "chat data", "trustcart ai",
}

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "to", "of", "and", "or",
    "in", "on", "for", "with", "at", "by", "from", "what", "which", "who", "how",
    "many", "much", "do", "does", "did", "can", "could", "would", "should", "you",
    "your", "i", "me", "my", "we", "our", "it", "this", "that", "these", "those",
    "show", "find", "give", "get", "tell", "looking", "want", "need", "prefer",
    "please", "pls", "plz", "have", "has", "sell", "available", "stock", "price",
    "cost", "rate", "rating", "rated", "best", "good", "top", "only", "ones", "one",
    "under", "below", "less", "than", "above", "over", "more", "between", "rs", "inr",
    "compare", "vs", "versus", "about", "explain", "items", "item", "products", "product",
    "material", "color", "colour", "around", "near", "within", "just", "some", "any",
}

CATEGORY_ALIASES: dict[str, tuple[str, str | None]] = {
    "t-shirt": ("Apparel", "T-Shirts"),
    "t-shirts": ("Apparel", "T-Shirts"),
    "shirt": ("Apparel", None),
    "shirts": ("Apparel", None),
    "linen shirt": ("Apparel", "Linen Shirts"),
    "polo": ("Apparel", "Polo Shirts"),
    "hoodie": ("Apparel", "Hoodies"),
    "hoodies": ("Apparel", "Hoodies"),
    "jeans": ("Apparel", "Denim Jeans"),
    "denim": ("Apparel", "Denim Jeans"),
    "kurta": ("Apparel", "Kurtas"),
    "kurtas": ("Apparel", "Kurtas"),
    "jacket": ("Apparel", "Jackets"),
    "jackets": ("Apparel", "Jackets"),
    "running shoe": ("Footwear", "Running Shoes"),
    "running shoes": ("Footwear", "Running Shoes"),
    "runner": ("Footwear", "Running Shoes"),
    "runners": ("Footwear", "Running Shoes"),
    "trail runner": ("Footwear", "Trail Runners"),
    "trail runners": ("Footwear", "Trail Runners"),
    "sneaker": ("Footwear", "Sneakers"),
    "sneakers": ("Footwear", "Sneakers"),
    "loafer": ("Footwear", "Loafers"),
    "loafers": ("Footwear", "Loafers"),
    "sandal": ("Footwear", "Sandals"),
    "sandals": ("Footwear", "Sandals"),
    "shoes": ("Footwear", None),
    "footwear": ("Footwear", None),
    "earbud": ("Electronics", "Wireless Earbuds"),
    "earbuds": ("Electronics", "Wireless Earbuds"),
    "smartwatch": ("Electronics", "Smartwatches"),
    "smartwatches": ("Electronics", "Smartwatches"),
    "speaker": ("Electronics", "Bluetooth Speakers"),
    "speakers": ("Electronics", "Bluetooth Speakers"),
    "keyboard": ("Electronics", "Mechanical Keyboards"),
    "keyboards": ("Electronics", "Mechanical Keyboards"),
    "power bank": ("Electronics", "Power Banks"),
    "power banks": ("Electronics", "Power Banks"),
    "usb-c hub": ("Electronics", "USB-C Hubs"),
    "usb c hub": ("Electronics", "USB-C Hubs"),
    "monitor": ("Electronics", "Monitors"),
    "monitors": ("Electronics", "Monitors"),
    "electronics": ("Electronics", None),
    "mug": ("Home & Kitchen", "Ceramic Mugs"),
    "mugs": ("Home & Kitchen", "Ceramic Mugs"),
    "air fryer": ("Home & Kitchen", "Air Fryers"),
    "air fryers": ("Home & Kitchen", "Air Fryers"),
    "bedsheet": ("Home & Kitchen", "Cotton Bedsheets"),
    "bedsheets": ("Home & Kitchen", "Cotton Bedsheets"),
    "desk lamp": ("Home & Kitchen", "Desk Lamps"),
    "desk lamps": ("Home & Kitchen", "Desk Lamps"),
    "skillet": ("Home & Kitchen", "Cast Iron Skillets"),
    "bottle": ("Home & Kitchen", "Insulated Bottles"),
    "bottles": ("Home & Kitchen", "Insulated Bottles"),
    "kitchen": ("Home & Kitchen", None),
    "backpack": ("Accessories", "Backpacks"),
    "backpacks": ("Accessories", "Backpacks"),
    "wallet": ("Accessories", "Leather Wallets"),
    "wallets": ("Accessories", "Leather Wallets"),
    "sunglasses": ("Accessories", "Sunglasses"),
    "organizer": ("Accessories", "Travel Organizers"),
    "laptop sleeve": ("Accessories", "Laptop Sleeves"),
    "sunscreen": ("Beauty & Personal Care", "Sunscreen SPF 50"),
    "serum": ("Beauty & Personal Care", "Vitamin C Serum"),
    "hair dryer": ("Beauty & Personal Care", "Hair Dryers"),
    "trimmer": ("Beauty & Personal Care", "Beard Trimmers"),
    "moisturizer": ("Beauty & Personal Care", "Moisturizers"),
    "yoga mat": ("Fitness & Sports", "Yoga Mats"),
    "yoga mats": ("Fitness & Sports", "Yoga Mats"),
    "dumbbell": ("Fitness & Sports", "Adjustable Dumbbells"),
    "dumbbells": ("Fitness & Sports", "Adjustable Dumbbells"),
    "resistance band": ("Fitness & Sports", "Resistance Bands"),
    "resistance bands": ("Fitness & Sports", "Resistance Bands"),
    "skipping rope": ("Fitness & Sports", "Skipping Ropes"),
    "duffel": ("Fitness & Sports", "Gym Duffels"),
    "fitness": ("Fitness & Sports", None),
    "notebook": ("Books & Stationery", "Hardcover Notebooks"),
    "notebooks": ("Books & Stationery", "Hardcover Notebooks"),
    "fountain pen": ("Books & Stationery", "Fountain Pens"),
    "planner": ("Books & Stationery", "Planners"),
    "planners": ("Books & Stationery", "Planners"),
    "mousepad": ("Books & Stationery", "Ergonomic Mousepads"),
}

COLORS = {
    "blue", "cobalt", "sky", "midnight", "plum", "pink", "warm blush", "blush",
    "black", "white", "navy", "olive", "charcoal", "mauve", "beige", "grey",
    "burgundy", "silver", "graphite", "cream", "terracotta", "sage", "tan",
    "espresso", "gold", "rose pink", "soft pink",
}

MATERIALS = {
    "cotton", "organic cotton", "pima cotton", "linen", "denim", "fleece",
    "polyester", "mesh", "knit mesh", "breathable mesh", "leather", "vegan leather",
    "suede", "canvas", "aluminum", "polycarbonate", "ceramic", "stainless steel",
    "cast iron", "bamboo", "nylon", "rubber", "brass", "paper", "wool",
}


@dataclass
class ParsedQuery:
    raw_query: str
    normalized_query: str
    product_ids: list[str] = field(default_factory=list)
    category: str | None = None
    subcategory: str | None = None
    max_price: int | None = None
    min_price: int | None = None
    min_rating: float | None = None
    in_stock_only: bool | None = None
    color: str | None = None
    material: str | None = None
    brand: str | None = None
    content_tokens: list[str] = field(default_factory=list)
    is_policy_query: bool = False
    is_comparison: bool = False
    is_overview: bool = False
    is_specific_lookup: bool = False


def normalize_text(text: str) -> str:
    cleaned = text.lower().strip()
    cleaned = cleaned.replace("₹", " rs ")
    # Remove thousands commas inside numbers (e.g. 2,000 -> 2000) before tokenizing
    cleaned = re.sub(r"(?<=\d),(?=\d)", "", cleaned)
    # Convert shorthand like 2k -> 2000
    cleaned = re.sub(r"\b(\d+(?:\.\d+)?)\s*k\b", lambda m: str(int(float(m.group(1)) * 1000)), cleaned)
    tokens = re.findall(r"[a-z0-9\-]+", cleaned)
    mapped = [CODE_MIX_MAP.get(t, t) for t in tokens]
    return " ".join(mapped)


def _extract_number(num_str: str) -> int:
    return int(float(num_str.replace(",", "")))


def parse_query(raw_query: str, known_brands: set[str] | None = None) -> ParsedQuery:
    normalized = normalize_text(raw_query)
    raw_lower = raw_query.lower()

    # Product IDs (e.g. TC-10001)
    product_ids = [m.upper() for m in re.findall(r"\bTC-\d{4,6}\b", raw_query, flags=re.IGNORECASE)]

    # Price constraints
    max_price: int | None = None
    min_price: int | None = None

    m_max = re.search(r"(?:under|below|less than|upto|up to|max|within)\s*(?:rs\.?|inr)?\s*([\d,]+)", normalized)
    if m_max:
        max_price = _extract_number(m_max.group(1))
    else:
        # Check reverse code-mixed pattern like "2000 under" (from "2k ke niche")
        m_rev = re.search(r"([\d,]+)\s*(?:of\s+)?(?:under|below)", normalized)
        if m_rev:
            max_price = _extract_number(m_rev.group(1))

    m_min = re.search(r"(?:above|over|more than|min|starting)\s*(?:rs\.?|inr)?\s*([\d,]+)", normalized)
    if m_min:
        min_price = _extract_number(m_min.group(1))

    # Rating constraint
    min_rating: float | None = None
    m_rat = re.search(r"(?:rating|rated|stars?)\s*(?:above|over|>=|at least)?\s*(\d(?:\.\d)?)|(\d(?:\.\d)?)\s*\+\s*(?:rating|stars?)", normalized)
    if m_rat:
        val = m_rat.group(1) or m_rat.group(2)
        if val:
            min_rating = float(val)

    # Stock constraint
    in_stock_only: bool | None = None
    if re.search(r"\b(in stock|available only|only available|only in stock)\b", normalized):
        in_stock_only = True

    # Category & subcategory
    category: str | None = None
    subcategory: str | None = None
    for alias in sorted(CATEGORY_ALIASES.keys(), key=len, reverse=True):
        if re.search(rf"\b{re.escape(alias)}\b", normalized):
            cat, sub = CATEGORY_ALIASES[alias]
            category = cat
            if sub:
                subcategory = sub
            break

    # Color & Material
    color: str | None = None
    for c in sorted(COLORS, key=len, reverse=True):
        if re.search(rf"\b{re.escape(c)}\b", normalized):
            color = c.title()
            break

    material: str | None = None
    for mat in sorted(MATERIALS, key=len, reverse=True):
        if re.search(rf"\b{re.escape(mat)}\b", normalized):
            material = mat.title()
            break

    # Brand
    brand: str | None = None
    if known_brands:
        for b in known_brands:
            if re.search(rf"\b{re.escape(b.lower())}\b", normalized):
                brand = b
                break

    # Intents
    is_policy = any(re.search(rf"\b{re.escape(pk)}\b", normalized) for pk in POLICY_KEYWORDS)
    # Disambiguate "available" alone when asking about products vs policy
    if is_policy and ("what products are available" in normalized or "is the" in normalized and "in stock" in normalized):
        is_policy = False

    is_comparison = bool(re.search(r"\b(compare|vs|versus|difference between)\b", normalized)) or len(product_ids) >= 2
    is_overview = bool(
        re.search(r"\b(what products are available|what do you sell|show catalogue|all categories|browse products)\b", normalized)
    )
    is_specific_lookup = bool(
        re.search(
            r"\b(what is the price|how much|price of|price\s+(?:please|pls)|is (?:the\s+)?.+\s+(?:in stock|available)|what is the rating|which .+ is cheapest|tell me the price|stock of)\b",
            normalized,
        )
    )

    # Meaningful content tokens (excluding stopwords, prices, and pure modifiers)
    tokens = re.findall(r"[a-z0-9\-]+", normalized)
    content_tokens: list[str] = []
    for t in tokens:
        if t in STOPWORDS:
            continue
        if t.isdigit():
            continue
        if re.match(r"^tc-\d+$", t):
            continue
        content_tokens.append(t)

    # Also keep raw_lower check for things like spf 50
    if "spf" in raw_lower and "spf" not in content_tokens:
        content_tokens.append("spf")

    return ParsedQuery(
        raw_query=raw_query,
        normalized_query=normalized,
        product_ids=product_ids,
        category=category,
        subcategory=subcategory,
        max_price=max_price,
        min_price=min_price,
        min_rating=min_rating,
        in_stock_only=in_stock_only,
        color=color,
        material=material,
        brand=brand,
        content_tokens=content_tokens,
        is_policy_query=is_policy,
        is_comparison=is_comparison,
        is_overview=is_overview,
        is_specific_lookup=is_specific_lookup,
    )


def merge_preferences(prev: ConversationPreferences, parsed: ParsedQuery) -> tuple[ConversationPreferences, bool]:
    """Merge multi-turn preferences; returns (updated_prefs, switched_topic)."""
    switched = False
    # Topic switch if user explicitly asks for a different category/subcategory
    if parsed.category and prev.category and parsed.category != prev.category:
        switched = True
    elif parsed.subcategory and prev.subcategory and parsed.subcategory != prev.subcategory:
        switched = True

    if switched:
        base = ConversationPreferences()
    else:
        base = prev.model_copy(deep=True)

    if parsed.category:
        base.category = parsed.category
    if parsed.subcategory:
        base.subcategory = parsed.subcategory
    if parsed.max_price is not None:
        base.max_price = parsed.max_price
    if parsed.min_price is not None:
        base.min_price = parsed.min_price
    if parsed.min_rating is not None:
        base.min_rating = parsed.min_rating
    if parsed.in_stock_only is not None:
        base.in_stock_only = parsed.in_stock_only
    if parsed.color:
        base.color = parsed.color
    if parsed.material:
        base.material = parsed.material
    if parsed.brand:
        base.brand = parsed.brand

    # Keep concise non-redundant keywords across refinement turns
    merged_kw = list(base.keywords)
    for tok in parsed.content_tokens:
        if tok not in merged_kw and len(tok) > 2:
            merged_kw.append(tok)
    base.keywords = merged_kw[-8:]
    return base, switched
