"""End-to-end integration tests for TrustCart API, grounding, clarification, refusal, and multi-turn memory."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.config import REFUSAL_MESSAGE
from backend.app.main import app


def test_full_trustcart_flows() -> None:
    with TestClient(app) as client:
        # 1. Health check
        h = client.get("/api/health")
        assert h.status_code == 200
        h_data = h.json()
        assert h_data["status"] == "ok"
        assert h_data["products_loaded"] == 5000
        assert h_data["policy_sections_loaded"] >= 10

        # 2. Product listing & filtering
        prods = client.get("/api/products", params={"category": "Apparel", "max_price": 2000, "availability": "in_stock"})
        assert prods.status_code == 200
        p_data = prods.json()
        assert p_data["total"] > 0
        for item in p_data["items"]:
            assert item["category"] == "Apparel"
            assert item["price_inr"] <= 2000
            assert item["stock"] > 0

        # 3. Single product detail
        detail = client.get("/api/products/TC-10001")
        assert detail.status_code == 200
        assert detail.json()["id"] == "TC-10001"
        assert detail.json()["price_inr"] == 2999

        # 4. Smart Clarification on ambiguous blue running shoe query
        clar = client.post(
            "/api/chat",
            json={"session_id": "test-clar", "message": "What is the price of the blue running shoe?"},
        )
        assert clar.status_code == 200
        c_data = clar.json()
        assert c_data["intent"] == "clarification"
        assert len(c_data["product_citations"]) == 3
        assert {c["product_id"] for c in c_data["product_citations"]} == {"TC-10001", "TC-10002", "TC-10003"}

        # 5. Honest Refusal on out-of-catalogue query
        ref = client.post(
            "/api/chat",
            json={"session_id": "test-ref", "message": "What is the price of iPhone 19 Pro Max?"},
        )
        assert ref.status_code == 200
        r_data = ref.json()
        assert r_data["intent"] == "refusal"
        assert REFUSAL_MESSAGE in r_data["reply"]
        assert r_data["grounding"]["verified"] is True

        # 6. Policy Assistant with Section citation
        pol = client.post(
            "/api/chat",
            json={"session_id": "test-pol", "message": "Explain your return policy."},
        )
        assert pol.status_code == 200
        pol_data = pol.json()
        assert pol_data["intent"] == "policy"
        assert pol_data["grounding"]["verified"] is True
        assert len(pol_data["policy_citations"]) >= 1

        # 7. Multi-turn Preference Memory
        sid = "test-mt"
        t1 = client.post("/api/chat", json={"session_id": sid, "message": "Show me T-shirts."}).json()
        assert t1["active_preferences"]["subcategory"] == "T-Shirts"

        t2 = client.post("/api/chat", json={"session_id": sid, "message": "Under ₹2,000."}).json()
        assert t2["active_preferences"]["subcategory"] == "T-Shirts"
        assert t2["active_preferences"]["max_price"] == 2000

        t3 = client.post("/api/chat", json={"session_id": sid, "message": "I prefer cotton."}).json()
        assert t3["active_preferences"]["subcategory"] == "T-Shirts"
        assert t3["active_preferences"]["max_price"] == 2000
        assert t3["active_preferences"]["material"] == "Cotton"
        assert t3["grounding"]["verified"] is True
        assert len(t3["products"]) > 0
        for p in t3["products"]:
            assert p["price_inr"] <= 2000
            assert "cotton" in p["material"].lower()

        # 8. Evaluation endpoint
        ev = client.get("/api/evaluate")
        assert ev.status_code == 200
        ev_data = ev.json()
        assert ev_data["total_questions"] == 150
        assert ev_data["hallucinated_price_count"] == 0
