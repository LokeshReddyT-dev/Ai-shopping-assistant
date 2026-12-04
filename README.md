# TrustCart — AI Shopping Assistant That Doesn't Lie

TrustCart is a responsive, Vibrant Sunset–themed AI shopping platform built with **React + Tailwind CSS + Lucide Icons** on the frontend and **Python + FastAPI + FAISS + scikit-learn** on the backend. Every product recommendation, price in `₹`, stock status, and store policy answer is strictly grounded in verified source files and checked by a validation layer before reaching the user.

---

## Project Structure

```text
shopping/
├── backend/
│   ├── app/
│   │   ├── config.py          # Pluggable file & offline model paths
│   │   ├── data_loader.py     # JSON/CSV catalogue & Markdown/TXT policy loader
│   │   ├── main.py            # FastAPI endpoints (/api/products, /api/chat, /api/policy, /api/evaluate)
│   │   └── models.py          # Pydantic schemas
│   ├── retrieval/
│   │   ├── embedder.py        # Pluggable offline embedder (SentenceTransformer or TF-IDF + LSA)
│   │   ├── faiss_index.py     # FAISS IndexFlatIP vector search + metadata filter
│   │   └── query_parser.py    # Natural-language, ungrammatical & code-mixed query parser + memory
│   ├── ai/
│   │   ├── llm_engine.py      # Pluggable offline instruct model wrapper + grounded synthesizer
│   │   └── assistant.py       # Multi-turn memory, smart clarification, honest refusal, policy QA
│   ├── validation/
│   │   └── grounding.py       # Strict verification of Product IDs, ₹ prices & Policy Sections
│   └── evaluation/
│       └── evaluate.py        # 150-question evaluation runner
├── data/
│   ├── generate_sample_data.py
│   ├── products.json          # 5,000-product catalogue
│   ├── policy.md              # Official Store & AI Transparency Policy
│   ├── test_questions.json    # 150 evaluation questions
│   └── eval_results.json      # Live benchmark results from evaluate.py
├── frontend/                  # React + Vite + Tailwind CSS + Lucide Icons
└── evaluate.py                # Root CLI entrypoint for running evaluation
```

---

## Quick Start

### 1. Backend Setup (Python + FastAPI)

```powershell
# Activate the virtual environment (or create one if needed)
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt

# (Optional) Regenerate sample 5,000-product catalogue & 150 test questions
.\.venv\Scripts\python.exe data\generate_sample_data.py

# Run the 150-question evaluation suite
.\.venv\Scripts\python.exe evaluate.py

# Start the FastAPI server
.\.venv\Scripts\uvicorn.exe backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 2. Frontend Setup (React + Tailwind CSS)

```powershell
cd frontend
npm install
npm run dev
```

Open `http://127.0.0.1:5173` in your browser. Vite automatically proxies `/api/*` requests to FastAPI on `http://127.0.0.1:8000`.

To build the production frontend bundle:

```powershell
cd frontend
npm run build
```

---

## Plugging In Custom Supplied Resources

TrustCart automatically detects supplied data and offline models via environment variables or standard file paths:

- **Product Catalogue (`.json` or `.csv`)**: Set `TRUSTCART_CATALOGUE_PATH` or place `products.json` / `products.csv` in `data/`.
- **Policy Document (`.md` or `.txt`)**: Set `TRUSTCART_POLICY_PATH` or place `policy.md` / `policy.txt` in `data/`.
- **Test Questions**: Set `TRUSTCART_TEST_QUESTIONS_PATH` or replace `data/test_questions.json`.
- **Pre-cached Offline Embedding Model**: Set `TRUSTCART_EMBEDDING_MODEL` (or place a local `SentenceTransformer` directory at `models/embedding`).
- **Pre-cached Offline Instruct Model**: Set `TRUSTCART_INSTRUCT_MODEL` (or place a local HuggingFace `AutoModelForCausalLM` directory at `models/instruct`).

---

## Key AI Capabilities

- **Natural-Language & Code-Mixed Search**: Understands shorthand (`2k`), ungrammatical phrasing, and Hinglish queries (`cotton tshirt 2k ke niche dikhao`).
- **Multi-Turn Preference Memory**: Combines requirements across turns (e.g., `"Show me T-shirts."` → `"Under ₹2,000."` → `"I prefer cotton."`).
- **Smart Clarification**: When multiple products match an ambiguous lookup (e.g., `"What is the price of the blue running shoe?"`), TrustCart lists the matching candidates and asks which specific Product ID you mean.
- **Honest Refusal**: Out-of-catalogue queries return `"I couldn't find this product in our catalogue. I don't want to provide inaccurate information."`
- **Strict Grounding & Validation**: Blocks unverified `₹` amounts or fabricated IDs before returning any answer.
