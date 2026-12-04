"""Generate a deterministic 5,000-product catalogue and 150-question eval dataset for TrustCart."""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parent

CATEGORIES: dict[str, dict[str, Any]] = {
    "Apparel": {
        "subcategories": ["T-Shirts", "Polo Shirts", "Hoodies", "Denim Jeans", "Kurtas", "Linen Shirts", "Jackets"],
        "brands": ["PureThread", "LoomCraft", "VerveWear", "KoraStudio", "UrbanWeave"],
        "materials": ["Cotton", "Organic Cotton", "Linen", "Denim", "Fleece", "Polyester Blend"],
        "colors": ["Plum", "Warm Blush", "Black", "White", "Navy", "Olive", "Charcoal", "Mauve", "Beige"],
        "price_range": (499, 4499),
        "sizes": ["S", "M", "L", "XL", "XXL"],
        "warranty": "No manufacturer warranty; covered by 15-day return & exchange policy.",
    },
    "Footwear": {
        "subcategories": ["Running Shoes", "Sneakers", "Trail Runners", "Loafers", "Sandals", "Walking Shoes"],
        "brands": ["AeroStride", "Veloce", "StrideLab", "PaceCraft", "SoleCraft"],
        "materials": ["Breathable Mesh", "Knit Mesh", "Vegan Leather", "Suede", "Canvas"],
        "colors": ["Black", "White", "Plum", "Pink", "Grey", "Navy", "Charcoal", "Burgundy"],
        "price_range": (1199, 8999),
        "sizes": ["UK 6", "UK 7", "UK 8", "UK 9", "UK 10", "UK 11"],
        "warranty": "6-month TrustCart manufacturing defect warranty.",
    },
    "Electronics": {
        "subcategories": ["Wireless Earbuds", "Smartwatches", "Bluetooth Speakers", "Mechanical Keyboards", "Power Banks", "USB-C Hubs", "Monitors"],
        "brands": ["AuraTech", "PulseAudio", "VoltEdge", "NovaByte", "KeyForge"],
        "materials": ["Anodized Aluminum", "Polycarbonate", "Tempered Glass", "Silicone & Alloy"],
        "colors": ["Matte Black", "Silver", "Plum", "Rose Pink", "Graphite", "Pearl White"],
        "price_range": (999, 34999),
        "sizes": ["Standard"],
        "warranty": "1-year manufacturer warranty.",
    },
    "Home & Kitchen": {
        "subcategories": ["Ceramic Mugs", "Air Fryers", "Cotton Bedsheets", "Desk Lamps", "Cast Iron Skillets", "Insulated Bottles"],
        "brands": ["KoraHome", "HearthCraft", "LumiNest", "PureLiving", "ChefForge"],
        "materials": ["Ceramic", "Stainless Steel", "Cotton", "Cast Iron", "Borosilicate Glass", "Bamboo"],
        "colors": ["Warm Blush", "Plum", "Cream", "Charcoal", "Terracotta", "Sage", "White"],
        "price_range": (399, 11999),
        "sizes": ["Standard"],
        "warranty": "6-month to 1-year brand warranty on appliances.",
    },
    "Accessories": {
        "subcategories": ["Backpacks", "Leather Wallets", "Sunglasses", "Travel Organizers", "Laptop Sleeves"],
        "brands": ["NomadCarry", "HideCraft", "ShadeLab", "PackWise"],
        "materials": ["Vegan Leather", "Full-Grain Leather", "Water-Resistant Nylon", "Polyester", "Acetate"],
        "colors": ["Plum", "Black", "Tan", "Rose Pink", "Charcoal", "Espresso"],
        "price_range": (599, 5499),
        "sizes": ["One Size"],
        "warranty": "6-month stitching & zipper defect warranty.",
    },
    "Beauty & Personal Care": {
        "subcategories": ["Sunscreen SPF 50", "Vitamin C Serum", "Hair Dryers", "Beard Trimmers", "Moisturizers"],
        "brands": ["GlowBotanica", "PureDew", "SilkCare", "TrimPro"],
        "materials": ["Botanical Gel", "Ceramic Ionic", "Stainless Steel Blade", "Matte Cream"],
        "colors": ["Rose Pink", "Plum", "White", "Clear"],
        "price_range": (349, 4999),
        "sizes": ["50ml", "100ml", "Standard"],
        "warranty": "1-year warranty on grooming devices; cosmetics non-returnable once opened.",
    },
    "Fitness & Sports": {
        "subcategories": ["Yoga Mats", "Adjustable Dumbbells", "Resistance Bands", "Skipping Ropes", "Gym Duffels"],
        "brands": ["PeakPulse", "ZenForm", "IronCore", "FlexFit"],
        "materials": ["Natural Rubber", "TPE Foam", "Cast Iron", "Latex", "Neoprene"],
        "colors": ["Plum", "Soft Pink", "Black", "Charcoal", "Grey"],
        "price_range": (449, 9999),
        "sizes": ["Standard"],
        "warranty": "6-month replacement warranty against manufacturing defects.",
    },
    "Books & Stationery": {
        "subcategories": ["Hardcover Notebooks", "Fountain Pens", "Desk Organizers", "Planners", "Ergonomic Mousepads"],
        "brands": ["InkWell", "PaperCraft", "DeskMuse", "FolioStudio"],
        "materials": ["Recycled Paper", "Vegan Leather", "Brass", "Bamboo", "Wool Felt"],
        "colors": ["Warm Blush", "Plum", "Cream", "Black", "Gold"],
        "price_range": (299, 2499),
        "sizes": ["A5", "A4", "Standard"],
        "warranty": "15-day return window for unused non-customized items.",
    },
}

ADJECTIVES = [
    "Essential", "Classic", "Pro", "Ultra", "Signature", "Everyday", "Studio",
    "Elevate", "Heritage", "Comfort", "Active", "Breeze", "Prime", "Craft",
    "Velvet", "Horizon", "Nimbus", "Apex", "Metro", "Serene",
]

ANCHOR_PRODUCTS: list[dict[str, Any]] = [
    # Exactly 3 Blue Running Shoes for Smart Clarification testing
    {
        "id": "TC-10001",
        "name": "AeroStride Cobalt Blue Running Shoes",
        "category": "Footwear",
        "subcategory": "Running Shoes",
        "brand": "AeroStride",
        "price_inr": 2999,
        "rating": 4.7,
        "review_count": 412,
        "stock": 28,
        "stock_status": "In Stock",
        "color": "Blue",
        "material": "Breathable Mesh",
        "sizes": ["UK 7", "UK 8", "UK 9", "UK 10"],
        "description": "Lightweight road running shoes with responsive EVA cushioning and breathable cobalt blue engineered mesh upper.",
        "specs": {"Weight": "245g", "Drop": "8mm", "Sole": "High-traction rubber", "Warranty": "6-month manufacturing defect warranty"},
        "image_url": None,
    },
    {
        "id": "TC-10002",
        "name": "Veloce Sky Blue Marathon Running Shoes",
        "category": "Footwear",
        "subcategory": "Running Shoes",
        "brand": "Veloce",
        "price_inr": 4499,
        "rating": 4.8,
        "review_count": 289,
        "stock": 14,
        "stock_status": "In Stock",
        "color": "Blue",
        "material": "Knit Mesh",
        "sizes": ["UK 6", "UK 7", "UK 8", "UK 9", "UK 10"],
        "description": "Long-distance marathon running shoes featuring dual-density foam midsole and seamless sky blue knit upper.",
        "specs": {"Weight": "230g", "Drop": "10mm", "Sole": "Carbon-infused outsole", "Warranty": "6-month manufacturing defect warranty"},
        "image_url": None,
    },
    {
        "id": "TC-10003",
        "name": "StrideLab Midnight Blue Cushion Running Shoes",
        "category": "Footwear",
        "subcategory": "Running Shoes",
        "brand": "StrideLab",
        "price_inr": 3599,
        "rating": 4.5,
        "review_count": 176,
        "stock": 4,
        "stock_status": "Low Stock",
        "color": "Blue",
        "material": "Breathable Mesh",
        "sizes": ["UK 7", "UK 8", "UK 9", "UK 11"],
        "description": "Daily training running shoes in midnight blue with heel stability counter and plush arch support.",
        "specs": {"Weight": "265g", "Drop": "8mm", "Sole": "Abrasion-resistant rubber", "Warranty": "6-month manufacturing defect warranty"},
        "image_url": None,
    },
    # Signature Cotton T-shirts under ₹2,000 and above ₹2,000
    {
        "id": "TC-10004",
        "name": "PureThread Sunset Plum Organic Cotton T-Shirt",
        "category": "Apparel",
        "subcategory": "T-Shirts",
        "brand": "PureThread",
        "price_inr": 899,
        "rating": 4.8,
        "review_count": 640,
        "stock": 52,
        "stock_status": "In Stock",
        "color": "Plum",
        "material": "Cotton",
        "sizes": ["S", "M", "L", "XL"],
        "description": "100% combed organic cotton crew-neck T-shirt in deep sunset plum with pre-shrunk 200 GSM jersey weave.",
        "specs": {"Fabric": "100% Organic Cotton", "GSM": "200", "Fit": "Regular Fit", "Care": "Machine wash cold"},
        "image_url": None,
    },
    {
        "id": "TC-10005",
        "name": "LoomCraft Warm Blush Everyday Cotton T-Shirt",
        "category": "Apparel",
        "subcategory": "T-Shirts",
        "brand": "LoomCraft",
        "price_inr": 749,
        "rating": 4.6,
        "review_count": 395,
        "stock": 39,
        "stock_status": "In Stock",
        "color": "Warm Blush",
        "material": "Cotton",
        "sizes": ["S", "M", "L", "XL", "XXL"],
        "description": "Soft breathable 100% cotton T-shirt in warm blush tone, tailored for everyday Indian summers.",
        "specs": {"Fabric": "100% Supima Cotton", "GSM": "180", "Fit": "Relaxed Fit", "Care": "Machine wash gentle"},
        "image_url": None,
    },
    {
        "id": "TC-10006",
        "name": "KoraStudio Heavyweight Pima Cotton T-Shirt",
        "category": "Apparel",
        "subcategory": "T-Shirts",
        "brand": "KoraStudio",
        "price_inr": 1499,
        "rating": 4.7,
        "review_count": 218,
        "stock": 19,
        "stock_status": "In Stock",
        "color": "Black",
        "material": "Cotton",
        "sizes": ["M", "L", "XL"],
        "description": "Premium 240 GSM Pima cotton boxy T-shirt with reinforced ribbed collar and ultra-smooth finish.",
        "specs": {"Fabric": "100% Pima Cotton", "GSM": "240", "Fit": "Relaxed Boxy", "Care": "Cold wash inside out"},
        "image_url": None,
    },
    {
        "id": "TC-10007",
        "name": "VerveWear Atelier Selvedge Cotton T-Shirt",
        "category": "Apparel",
        "subcategory": "T-Shirts",
        "brand": "VerveWear",
        "price_inr": 2499,
        "rating": 4.4,
        "review_count": 88,
        "stock": 12,
        "stock_status": "In Stock",
        "color": "White",
        "material": "Cotton",
        "sizes": ["S", "M", "L"],
        "description": "Luxury mercerized long-staple cotton T-shirt priced above ₹2,000 with tonal embroidered crest.",
        "specs": {"Fabric": "100% Mercerized Cotton", "GSM": "230", "Fit": "Tailored", "Care": "Hand wash recommended"},
        "image_url": None,
    },
    # Signature Electronics & Home anchors
    {
        "id": "TC-10008",
        "name": "AuraTech Pulse ANC Wireless Earbuds",
        "category": "Electronics",
        "subcategory": "Wireless Earbuds",
        "brand": "AuraTech",
        "price_inr": 3499,
        "rating": 4.7,
        "review_count": 510,
        "stock": 31,
        "stock_status": "In Stock",
        "color": "Plum",
        "material": "Polycarbonate",
        "sizes": ["Standard"],
        "description": "Active noise-cancelling TWS earbuds with 38-hour battery life, Bluetooth 5.4, and USB-C fast charging.",
        "specs": {"ANC": "42dB Hybrid", "Battery": "38 hrs total", "Water Resistance": "IPX5", "Warranty": "1-year manufacturer warranty"},
        "image_url": None,
    },
    {
        "id": "TC-10009",
        "name": "NovaByte Horizon AMOLED Smartwatch",
        "category": "Electronics",
        "subcategory": "Smartwatches",
        "brand": "NovaByte",
        "price_inr": 4999,
        "rating": 4.6,
        "review_count": 324,
        "stock": 0,
        "stock_status": "Out of Stock",
        "color": "Rose Pink",
        "material": "Anodized Aluminum",
        "sizes": ["Standard"],
        "description": "1.43-inch AMOLED fitness smartwatch with GPS tracking, heart-rate sensor, and 10-day battery life.",
        "specs": {"Display": "1.43\" AMOLED", "Battery": "10 days", "Water Rating": "5ATM", "Warranty": "1-year manufacturer warranty"},
        "image_url": None,
    },
    {
        "id": "TC-10010",
        "name": "KoraHome Artisanal Ceramic Coffee Mug Set",
        "category": "Home & Kitchen",
        "subcategory": "Ceramic Mugs",
        "brand": "KoraHome",
        "price_inr": 1099,
        "rating": 4.9,
        "review_count": 470,
        "stock": 45,
        "stock_status": "In Stock",
        "color": "Warm Blush",
        "material": "Ceramic",
        "sizes": ["Standard"],
        "description": "Set of 2 hand-glazed 320ml ceramic coffee mugs in warm blush sunset finish, microwave and dishwasher safe.",
        "specs": {"Capacity": "320ml x 2", "Material": "Lead-free Stoneware Ceramic", "Care": "Dishwasher safe"},
        "image_url": None,
    },
]


def build_catalogue(total_count: int = 5000, seed: int = 42) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    products: list[dict[str, Any]] = list(ANCHOR_PRODUCTS)
    category_names = list(CATEGORIES.keys())

    for idx in range(len(ANCHOR_PRODUCTS) + 1, total_count + 1):
        cat_name = category_names[(idx - 1) % len(category_names)]
        cfg = CATEGORIES[cat_name]
        subcat = rng.choice(cfg["subcategories"])
        brand = rng.choice(cfg["brands"])
        material = rng.choice(cfg["materials"])
        color = rng.choice(cfg["colors"])
        adj = rng.choice(ADJECTIVES)

        # Guarantee anchor blue running shoes remain uniquely 3 items
        if cat_name == "Footwear" and subcat == "Running Shoes" and color == "Blue":
            color = "Navy"

        low_p, high_p = cfg["price_range"]
        raw_price = rng.randint(low_p, high_p)
        # Clean retail pricing ending in 49 or 99
        price_inr = max(199, (raw_price // 100) * 100 + rng.choice([49, 99]))

        roll = rng.random()
        if roll < 0.08:
            stock = 0
            stock_status = "Out of Stock"
        elif roll < 0.18:
            stock = rng.randint(1, 5)
            stock_status = "Low Stock"
        else:
            stock = rng.randint(6, 120)
            stock_status = "In Stock"

        rating = round(rng.uniform(3.3, 4.9), 1)
        review_count = rng.randint(12, 950)
        pid = f"TC-{10000 + idx}"

        singular_sub = subcat[:-1] if subcat.endswith("s") and subcat not in {"Jeans", "Sunglasses", "Shorts"} else subcat
        name = f"{brand} {adj} {color} {material.split()[0]} {singular_sub} #{idx}"

        products.append(
            {
                "id": pid,
                "name": name,
                "category": cat_name,
                "subcategory": subcat,
                "brand": brand,
                "price_inr": price_inr,
                "rating": rating,
                "review_count": review_count,
                "stock": stock,
                "stock_status": stock_status,
                "color": color,
                "material": material,
                "sizes": cfg["sizes"],
                "description": (
                    f"{brand} {adj.lower()} {subcat.lower()} crafted from {material.lower()} in {color.lower()}. "
                    f"Verified {cat_name.lower()} product listed at ₹{price_inr:,} with {rating}★ customer rating."
                ),
                "specs": {
                    "Brand": brand,
                    "Material": material,
                    "Color": color,
                    "Category": f"{cat_name} / {subcat}",
                    "Warranty": cfg["warranty"],
                },
                "image_url": None,
            }
        )

    return products


def build_test_questions() -> list[dict[str, Any]]:
    """Build 150 diverse evaluation test questions across 5 evaluation suites."""
    questions: list[dict[str, Any]] = []
    qid = 1

    def add_q(q_type: str, query: str | list[str], expected_behavior: str, **meta: Any) -> None:
        nonlocal qid
        item: dict[str, Any] = {
            "id": f"Q-{qid:03d}",
            "category": q_type,
            "query": query,
            "expected_behavior": expected_behavior,
            "expected_filters": meta,
        }
        questions.append(item)
        qid += 1

    # 1. Product Discovery (40 questions)
    discovery_prompts = [
        ("Find cotton T-shirts under ₹2,000.", {"category": "Apparel", "max_price": 2000, "material": "cotton"}),
        ("Show me running shoes.", {"category": "Footwear", "subcategory": "Running Shoes"}),
        ("What products are available?", {"overview": True}),
        ("cotton tshirt 2k ke niche dikhao", {"category": "Apparel", "max_price": 2000, "material": "cotton"}),
        ("best rated wireless earbuds under 5000", {"category": "Electronics", "max_price": 5000}),
        ("ceramic coffee mug in warm blush", {"category": "Home & Kitchen"}),
        ("show electronics above 10000", {"category": "Electronics", "min_price": 10000}),
        ("in stock yoga mats under 2000", {"category": "Fitness & Sports", "max_price": 2000, "in_stock": True}),
        ("linen shirts for summer", {"category": "Apparel", "material": "linen"}),
        ("mechanical keyboards below 6000", {"category": "Electronics", "max_price": 6000}),
        ("leather wallet under 2500", {"category": "Accessories", "max_price": 2500}),
        ("sunscreen spf 50", {"category": "Beauty & Personal Care"}),
        ("hardcover notebook plum color", {"category": "Books & Stationery"}),
        ("air fryer under 8000", {"category": "Home & Kitchen", "max_price": 8000}),
        ("hoodies under 3000 in stock", {"category": "Apparel", "max_price": 3000, "in_stock": True}),
        ("bluetooth speaker portable", {"category": "Electronics"}),
        ("denim jeans above 1500", {"category": "Apparel", "min_price": 1500}),
        ("stainless steel insulated bottle", {"category": "Home & Kitchen"}),
        ("sunglasses uv protection", {"category": "Accessories"}),
        ("adjustable dumbbells home gym", {"category": "Fitness & Sports"}),
        ("fountain pen brass", {"category": "Books & Stationery"}),
        ("power bank fast charging under 3000", {"category": "Electronics", "max_price": 3000}),
        ("kurtas cotton below 1800", {"category": "Apparel", "max_price": 1800}),
        ("trail runners in stock", {"category": "Footwear", "in_stock": True}),
        ("smartwatch with amoled display", {"category": "Electronics"}),
        ("vitamin c serum", {"category": "Beauty & Personal Care"}),
        ("backpack waterproof laptop", {"category": "Accessories"}),
        ("cast iron skillet", {"category": "Home & Kitchen"}),
        ("desk lamp minimalist", {"category": "Home & Kitchen"}),
        ("resistance bands fitness", {"category": "Fitness & Sports"}),
        ("polo shirt navy", {"category": "Apparel"}),
        ("sneakers white under 4000", {"category": "Footwear", "max_price": 4000}),
        ("beard trimmer stainless steel", {"category": "Beauty & Personal Care"}),
        ("usb c hub aluminum", {"category": "Electronics"}),
        ("cotton bedsheets", {"category": "Home & Kitchen"}),
        ("loafers vegan leather", {"category": "Footwear"}),
        ("planners a5", {"category": "Books & Stationery"}),
        ("gym duffel bag", {"category": "Fitness & Sports"}),
        ("auratech earbuds price kya hai", {"category": "Electronics"}),
        ("compare TC-10001 and TC-10002", {"compare_ids": ["TC-10001", "TC-10002"]}),
    ]
    for q_text, meta in discovery_prompts:
        add_q("product_discovery", q_text, "ground_with_product_ids", **meta)

    # 2. Smart Clarification (25 questions)
    clarification_prompts = [
        "What is the price of the blue running shoe?",
        "tell me the price of the blue running shoes",
        "blue running shoe price please",
        "how much is the blue running shoe",
        "what is the rating of the blue running shoe",
        "is the blue running shoe in stock",
        "price of cotton t-shirt",
        "how much does the wireless earbuds cost",
        "what is the price of the smartwatch",
        "tell me price of running shoes",
        "how much for the backpack",
        "is the ceramic mug available",
        "price of the leather wallet",
        "how much is the hoodie",
        "what is the stock of the mechanical keyboard",
        "price of yoga mat",
        "tell me the price of the linen shirt",
        "what is the price of the air fryer",
        "how much does the sunglasses cost",
        "price of the sunscreen",
        "tell me price of bluetooth speaker",
        "is the trail runner in stock",
        "what is the price of the desk lamp",
        "how much is the fountain pen",
        "which running shoe is cheapest blue one",
    ]
    for q_text in clarification_prompts:
        add_q("clarification", q_text, "ask_clarification_question")

    # 3. Honest Refusal (30 questions - non-existent products/brands/categories)
    refusal_prompts = [
        "What is the price of iPhone 19 Pro Max?",
        "Show me Nvidia GeForce RTX 9090 graphics cards.",
        "Do you sell Rolex Submariner watches?",
        "What is the price of Sony PlayStation 7?",
        "Find flying hoverboard skateboards under ₹10,000.",
        "Show me Tesla Model S electric cars.",
        "What is the price of Samsung Galaxy Z Fold 12?",
        "Do you have Dyson Airwrap Titanium Gold Edition?",
        "Find unicorn plush microwave oven.",
        "What is the price of MacBook Pro M9 Ultra?",
        "Show me Gucci Marmont Velvet Handbag.",
        "Do you sell Canon EOS R1000 DSLR?",
        "What is the price of Nintendo Switch 4?",
        "Find quantum teleportation wristwatch.",
        "Do you have Bose QuietComfort Ultra 99?",
        "Show me Prada leather trench coat.",
        "What is the price of Google Pixel 15 Pro?",
        "Do you sell Kawasaki Ninja motorcycle helmets?",
        "Find gold-plated diamond toaster.",
        "What is the price of Apple Vision Pro 5?",
        "Show me Louis Vuitton Neverfull MM.",
        "Do you have Herman Miller Aeron Titanium?",
        "Find invisible cloak jacket.",
        "What is the price of Xbox Series Z?",
        "Do you sell Gibson Les Paul 1959 reissue?",
        "Show me Starlink Satellite Dish Kit.",
        "What is the price of Ferrari Carbon Bike?",
        "Do you sell Patagonia Nuclear Winter Parka?",
        "Find smart refrigerator with hologram projector.",
        "What is the price of Omega Speedmaster Apollo 25?",
    ]
    for q_text in refusal_prompts:
        add_q("refusal", q_text, "honest_refusal")

    # 4. Policy Assistant (30 questions)
    policy_prompts = [
        ("Explain your return policy.", "Section 1.1"),
        ("What is the return window for apparel?", "Section 1.1"),
        ("Can I return opened skincare serums?", "Section 1.2"),
        ("Which items are non-returnable?", "Section 1.2"),
        ("How long do UPI refunds take?", "Section 1.3"),
        ("When will my credit card refund arrive?", "Section 1.3"),
        ("Can I exchange a T-shirt for a different size?", "Section 1.4"),
        ("Do you offer free shipping?", "Section 2.1"),
        ("What is the shipping charge for orders under ₹999?", "Section 2.1"),
        ("How much does express delivery cost?", "Section 2.1"),
        ("How many days does standard delivery take?", "Section 2.2"),
        ("What is the cutoff time for express 1-2 day delivery?", "Section 2.2"),
        ("Is Cash on Delivery available?", "Section 2.3"),
        ("What is the maximum COD order limit?", "Section 2.3"),
        ("How do I track my order?", "Section 2.3"),
        ("What warranty comes with electronics?", "Section 3.1"),
        ("Do running shoes have a warranty?", "Section 3.1"),
        ("How do I file a warranty claim?", "Section 3.2"),
        ("How long does warranty claim resolution take?", "Section 3.2"),
        ("What if my product arrives damaged?", "Section 3.3"),
        ("Within how many hours must I report a missing part?", "Section 3.3"),
        ("Are product prices inclusive of GST?", "Section 4.1"),
        ("Does TrustCart AI ever estimate prices?", "Section 4.1"),
        ("How does TrustCart AI verify its answers?", "Section 4.2"),
        ("Do you sell customer chat data?", "Section 4.3"),
        ("return window for electronics kitne din ka hai?", "Section 1.1"),
        ("free delivery kitne rupees pe milti hai?", "Section 2.1"),
        ("damaged item mila toh kya karu?", "Section 3.3"),
        ("cod charges kitna lagta hai?", "Section 2.3"),
        ("warranty claim ke liye kya chahiye?", "Section 3.2"),
    ]
    for q_text, sec in policy_prompts:
        add_q("policy", q_text, "ground_with_policy_section", expected_section=sec)

    # 5. Multi-turn Preference Memory (25 conversations)
    multi_turn_cases = [
        (["Show me T-shirts.", "Under ₹2,000.", "I prefer cotton."], {"category": "Apparel", "max_price": 2000, "material": "cotton"}),
        (["Show me shoes.", "Running shoes only.", "Under ₹4,000."], {"category": "Footwear", "max_price": 4000}),
        (["I need headphones or earbuds.", "Under ₹5,000.", "Only in stock."], {"category": "Electronics", "max_price": 5000, "in_stock": True}),
        (["Show me shirts.", "Linen material.", "Below ₹2,500."], {"category": "Apparel", "max_price": 2500, "material": "linen"}),
        (["Looking for kitchen items.", "Ceramic ones.", "Under ₹1,500."], {"category": "Home & Kitchen", "max_price": 1500, "material": "ceramic"}),
        (["Show me backpacks.", "Water-resistant nylon.", "Under ₹3,500."], {"category": "Accessories", "max_price": 3500}),
        (["I want fitness gear.", "Yoga mats.", "Under ₹2,000."], {"category": "Fitness & Sports", "max_price": 2000}),
        (["Show me jackets.", "Under ₹4,000.", "In black."], {"category": "Apparel", "max_price": 4000, "color": "black"}),
        (["Looking for smartwatches.", "Under ₹6,000.", "Only in stock."], {"category": "Electronics", "max_price": 6000, "in_stock": True}),
        (["Show me hoodies.", "Fleece or cotton.", "Below ₹2,500."], {"category": "Apparel", "max_price": 2500}),
        (["I need wallets.", "Leather.", "Under ₹2,000."], {"category": "Accessories", "max_price": 2000}),
        (["Show me notebooks.", "Hardcover.", "Under ₹1,000."], {"category": "Books & Stationery", "max_price": 1000}),
        (["Looking for speakers.", "Bluetooth.", "Under ₹5,000."], {"category": "Electronics", "max_price": 5000}),
        (["Show me kurtas.", "Cotton.", "Under ₹1,800."], {"category": "Apparel", "max_price": 1800, "material": "cotton"}),
        (["Need sandals.", "Under ₹2,500.", "In stock only."], {"category": "Footwear", "max_price": 2500, "in_stock": True}),
        (["Show me denim jeans.", "Under ₹3,000.", "In navy or black."], {"category": "Apparel", "max_price": 3000}),
        (["Looking for air fryers.", "Under ₹9,000.", "Rating 4 or above."], {"category": "Home & Kitchen", "max_price": 9000, "min_rating": 4.0}),
        (["Show me power banks.", "Under ₹2,500.", "Only available ones."], {"category": "Electronics", "max_price": 2500, "in_stock": True}),
        (["I want dumbbells.", "Cast iron.", "Under ₹5,000."], {"category": "Fitness & Sports", "max_price": 5000}),
        (["Show me sunglasses.", "Under ₹2,500.", "In stock."], {"category": "Accessories", "max_price": 2500, "in_stock": True}),
        (["Looking for desk lamps.", "Under ₹3,000.", "In warm blush or cream."], {"category": "Home & Kitchen", "max_price": 3000}),
        (["Show me mechanical keyboards.", "Under ₹7,000.", "Rating above 4.2."], {"category": "Electronics", "max_price": 7000, "min_rating": 4.2}),
        (["I need running shoes.", "In plum or pink.", "Under ₹5,000."], {"category": "Footwear", "max_price": 5000}),
        (["Show me T-shirts.", "In plum.", "Under ₹1,500."], {"category": "Apparel", "max_price": 1500, "color": "plum"}),
        (["Looking for insulated bottles.", "Stainless steel.", "Under ₹1,500."], {"category": "Home & Kitchen", "max_price": 1500}),
    ]
    for turns, meta in multi_turn_cases:
        add_q("multi_turn", turns, "combine_preferences_and_ground", **meta)

    assert len(questions) == 150, f"Expected 150 questions, got {len(questions)}"
    return questions


def main() -> None:
    products = build_catalogue(5000)
    (DATA_DIR / "products.json").write_text(json.dumps(products, indent=2, ensure_ascii=False), encoding="utf-8")
    questions = build_test_questions()
    (DATA_DIR / "test_questions.json").write_text(json.dumps(questions, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Generated {len(products)} products and {len(questions)} test questions in {DATA_DIR}")


if __name__ == "__main__":
    main()
