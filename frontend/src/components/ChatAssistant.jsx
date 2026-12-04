import React, { useEffect, useRef, useState } from "react";
import {
  Bot,
  FileText,
  RotateCcw,
  Send,
  ShieldCheck,
  Sparkles,
  Tag,
  User,
} from "lucide-react";
import { resetChatSession, sendChatMessage } from "../api/client";

const WELCOME_MESSAGE =
  "Hello! I'm TrustCart AI. I can help you discover products, compare prices, and answer shopping questions using verified catalogue information.";

const SUGGESTED_QUESTIONS = [
  "Find cotton T-shirts under ₹2,000.",
  "Show me running shoes.",
  "What products are available?",
  "Explain your return policy.",
];

const QUICK_TEST_PROMPTS = [
  { label: "Smart Clarification", query: "What is the price of the blue running shoe?" },
  { label: "Honest Refusal", query: "What is the price of iPhone 19 Pro Max?" },
  { label: "Code-Mixed Query", query: "cotton tshirt 2k ke niche dikhao" },
];

export default function ChatAssistant({
  queuedQuery,
  onClearQueuedQuery,
  onSelectProduct,
  onOpenPolicySection,
}) {
  const [sessionId] = useState(() => `tc-${Math.random().toString(36).slice(2, 10)}`);
  const [messages, setMessages] = useState([
    {
      id: "welcome",
      role: "assistant",
      content: WELCOME_MESSAGE,
      intent: "overview",
      products: [],
      product_citations: [],
      policy_citations: [],
      grounding: { verified: true, cited_product_ids: [], cited_policy_sections: [] },
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [preferences, setPreferences] = useState(null);
  const scrollRef = useRef(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, loading]);

  const submitQuery = async (text) => {
    const trimmed = text.trim();
    if (!trimmed || loading) return;

    const userMsg = {
      id: `u-${Date.now()}`,
      role: "user",
      content: trimmed,
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const resp = await sendChatMessage(sessionId, trimmed, false);
      setPreferences(resp.active_preferences);
      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: "assistant",
          content: resp.reply,
          intent: resp.intent,
          products: resp.products || [],
          product_citations: resp.product_citations || [],
          policy_citations: resp.policy_citations || [],
          grounding: resp.grounding,
          latency_ms: resp.latency_ms,
          total_tokens: resp.total_tokens,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          role: "assistant",
          content:
            "Unable to reach the TrustCart verification backend right now. Please ensure the FastAPI server is running.",
          intent: "refusal",
          products: [],
          product_citations: [],
          policy_citations: [],
          grounding: { verified: false, cited_product_ids: [], cited_policy_sections: [] },
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (queuedQuery) {
      submitQuery(queuedQuery);
      onClearQueuedQuery();
    }
  }, [queuedQuery]);

  const handleClear = async () => {
    try {
      await resetChatSession(sessionId);
    } catch {
      // Ignore network errors on local reset
    }
    setPreferences(null);
    setMessages([
      {
        id: "welcome-reset",
        role: "assistant",
        content: WELCOME_MESSAGE,
        intent: "overview",
        products: [],
        product_citations: [],
        policy_citations: [],
        grounding: { verified: true, cited_product_ids: [], cited_policy_sections: [] },
      },
    ]);
  };

  const activePrefChips = [];
  if (preferences) {
    if (preferences.category) activePrefChips.push(`Category: ${preferences.category}`);
    if (preferences.subcategory) activePrefChips.push(`Type: ${preferences.subcategory}`);
    if (preferences.max_price) activePrefChips.push(`Max: ₹${preferences.max_price.toLocaleString("en-IN")}`);
    if (preferences.min_price) activePrefChips.push(`Min: ₹${preferences.min_price.toLocaleString("en-IN")}`);
    if (preferences.material) activePrefChips.push(`Material: ${preferences.material}`);
    if (preferences.color) activePrefChips.push(`Color: ${preferences.color}`);
    if (preferences.in_stock_only) activePrefChips.push("In Stock Only");
  }

  return (
    <section id="assistant" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
      <div className="mb-8 flex flex-col justify-between gap-4 md:flex-row md:items-end">
        <div>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-[#D59CC5]/40 px-3.5 py-1 text-xs font-bold uppercase tracking-wider text-[#4D3A4D]">
            <Sparkles className="h-3.5 w-3.5 text-[#BE5CA9]" />
            Conversational AI Grounded in FAISS
          </span>
          <h2 className="mt-2 font-display text-3xl font-bold text-[#4D3A4D] sm:text-4xl">
            AI Shopping Assistant
          </h2>
          <p className="mt-1 text-sm text-[#4D3A4D]/75">
            Every recommendation cites verified Product IDs and Policy Sections—never fabricated prices.
          </p>
        </div>

        <button
          type="button"
          onClick={handleClear}
          className="inline-flex items-center gap-2 self-start rounded-xl border border-[#D59CC5] bg-[#FCF8F8] px-4 py-2 text-xs font-bold text-[#4D3A4D] shadow-sm transition hover:border-[#BE5CA9] hover:bg-[#EADADA]"
        >
          <RotateCcw className="h-3.5 w-3.5 text-[#BE5CA9]" />
          Clear Chat & Reset Memory
        </button>
      </div>

      {/* Chat Shell */}
      <div className="overflow-hidden rounded-3xl border border-[#D59CC5] bg-[#FCF8F8] shadow-sunset">
        {/* Top Bar with Active Multi-Turn Memory */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-[#D59CC5]/50 bg-[#4D3A4D] px-5 py-3.5 text-[#EADADA]">
          <div className="flex items-center gap-3">
            <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#BE5CA9] text-white">
              <Bot className="h-5 w-5" />
            </div>
            <div>
              <p className="text-sm font-bold text-white">TrustCart AI</p>
              <p className="text-[11px] text-[#D59CC5]">
                Verified Catalogue + Policy Assistant · Multi-turn Memory Active
              </p>
            </div>
          </div>

          {activePrefChips.length > 0 && (
            <div className="flex flex-wrap items-center gap-1.5">
              <span className="text-[11px] font-semibold text-[#D59CC5]">
                Remembered:
              </span>
              {activePrefChips.map((chip) => (
                <span
                  key={chip}
                  className="rounded-full border border-[#D59CC5]/50 bg-[#664E66] px-2.5 py-0.5 text-[11px] font-medium text-[#EADADA]"
                >
                  {chip}
                </span>
              ))}
            </div>
          )}
        </div>

        {/* Messages Scroll Area */}
        <div
          ref={scrollRef}
          className="h-[440px] space-y-5 overflow-y-auto bg-gradient-to-b from-[#FCF8F8] to-[#F5ECEC] p-5 sm:p-6"
        >
          {messages.map((msg) => {
            const isUser = msg.role === "user";
            return (
              <div
                key={msg.id}
                className={`flex items-start gap-3 ${isUser ? "flex-row-reverse" : ""}`}
              >
                {/* Avatar */}
                <div
                  className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-xl shadow-sm ${
                    isUser
                      ? "bg-[#BE5CA9] text-white"
                      : "bg-[#4D3A4D] text-[#EADADA]"
                  }`}
                >
                  {isUser ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
                </div>

                {/* Bubble */}
                <div
                  className={`max-w-[85%] space-y-3 rounded-2xl px-4 py-3.5 text-sm leading-relaxed shadow-sm sm:max-w-[78%] ${
                    isUser
                      ? "rounded-tr-sm bg-[#BE5CA9] text-white"
                      : "rounded-tl-sm border border-[#D59CC5]/60 bg-white text-[#4D3A4D]"
                  }`}
                >
                  <div className="whitespace-pre-line">{msg.content}</div>

                  {/* Inline Product Cards inside AI reply */}
                  {!isUser && msg.products?.length > 0 && (
                    <div className="grid gap-2.5 pt-1 sm:grid-cols-2">
                      {msg.products.slice(0, 4).map((p) => (
                        <button
                          key={p.id}
                          type="button"
                          onClick={() => onSelectProduct(p)}
                          className="flex flex-col justify-between rounded-xl border border-[#D59CC5]/60 bg-[#FCF8F8] p-3 text-left transition hover:border-[#BE5CA9] hover:bg-[#EADADA]/50"
                        >
                          <div className="flex items-center justify-between gap-2">
                            <span className="rounded bg-[#4D3A4D] px-1.5 py-0.5 font-mono text-[10px] font-bold text-[#EADADA]">
                              {p.id}
                            </span>
                            <span className="text-xs font-bold text-[#BE5CA9]">
                              ₹{p.price_inr.toLocaleString("en-IN")}
                            </span>
                          </div>
                          <p className="mt-1.5 line-clamp-1 text-xs font-bold text-[#4D3A4D]">
                            {p.name}
                          </p>
                          <p className="mt-0.5 text-[11px] text-[#4D3A4D]/70">
                            {p.rating.toFixed(1)}★ · {p.stock_status}
                          </p>
                        </button>
                      ))}
                    </div>
                  )}

                  {/* Policy Citations */}
                  {!isUser && msg.policy_citations?.length > 0 && (
                    <div className="flex flex-wrap gap-2 pt-1">
                      {msg.policy_citations.map((pol) => (
                        <button
                          key={pol.section_id}
                          type="button"
                          onClick={() => onOpenPolicySection(pol.section_id)}
                          className="inline-flex items-center gap-1.5 rounded-full border border-[#D59CC5] bg-[#EADADA]/60 px-3 py-1 text-[11px] font-semibold text-[#4D3A4D] transition hover:bg-[#D59CC5]/50"
                        >
                          <FileText className="h-3 w-3 text-[#BE5CA9]" />
                          {pol.section_id}: {pol.title}
                        </button>
                      ))}
                    </div>
                  )}

                  {/* Grounding & Telemetry Footer */}
                  {!isUser && msg.id !== "welcome" && msg.id !== "welcome-reset" && (
                    <div className="flex flex-wrap items-center gap-2 border-t border-[#D59CC5]/35 pt-2 text-[11px] text-[#4D3A4D]/70">
                      <span className="inline-flex items-center gap-1 font-semibold text-[#BE5CA9]">
                        <ShieldCheck className="h-3.5 w-3.5" />
                        {msg.grounding?.verified ? "Verified Grounding" : "Refusal Guard"}
                      </span>
                      {msg.intent && (
                        <span className="inline-flex items-center gap-1 rounded-full bg-[#EADADA] px-2 py-0.5 text-[10px] font-semibold uppercase text-[#4D3A4D]">
                          <Tag className="h-2.5 w-2.5 text-[#BE5CA9]" />
                          {msg.intent.replace("_", " ")}
                        </span>
                      )}
                      {msg.latency_ms !== undefined && (
                        <span>· {msg.latency_ms} ms</span>
                      )}
                      {msg.total_tokens !== undefined && (
                        <span>· {msg.total_tokens} tokens</span>
                      )}
                    </div>
                  )}
                </div>
              </div>
            );
          })}

          {/* Typing Indicator */}
          {loading && (
            <div className="flex items-start gap-3">
              <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#4D3A4D] text-[#EADADA]">
                <Bot className="h-4 w-4" />
              </div>
              <div className="flex items-center gap-1.5 rounded-2xl rounded-tl-sm border border-[#D59CC5]/60 bg-white px-4 py-3.5">
                <span className="typing-dot-1 h-2 w-2 rounded-full bg-[#BE5CA9]" />
                <span className="typing-dot-2 h-2 w-2 rounded-full bg-[#BE5CA9]" />
                <span className="typing-dot-3 h-2 w-2 rounded-full bg-[#BE5CA9]" />
              </div>
            </div>
          )}
        </div>

        {/* Suggested Questions + Input */}
        <div className="space-y-3 border-t border-[#D59CC5]/50 bg-[#FCF8F8] p-4 sm:p-5">
          <div className="flex flex-wrap items-center gap-2">
            {SUGGESTED_QUESTIONS.map((q) => (
              <button
                key={q}
                type="button"
                onClick={() => submitQuery(q)}
                className="rounded-full border border-[#D59CC5] bg-[#EADADA]/60 px-3.5 py-1.5 text-xs font-semibold text-[#4D3A4D] transition hover:border-[#BE5CA9] hover:bg-[#BE5CA9] hover:text-white"
              >
                {q}
              </button>
            ))}
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <span className="text-[11px] font-semibold text-[#4D3A4D]/65">
              Quick tests:
            </span>
            {QUICK_TEST_PROMPTS.map((item) => (
              <button
                key={item.label}
                type="button"
                onClick={() => submitQuery(item.query)}
                className="rounded-full border border-[#D59CC5]/60 bg-white px-2.5 py-1 text-[11px] font-medium text-[#4D3A4D]/85 transition hover:border-[#BE5CA9] hover:text-[#BE5CA9]"
              >
                {item.label}: “{item.query}”
              </button>
            ))}
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              submitQuery(input);
            }}
            className="flex items-center gap-2.5"
          >
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about products, ₹ budgets, comparisons, or store policies..."
              className="flex-1 rounded-xl border border-[#D59CC5] bg-white px-4 py-3 text-sm text-[#4D3A4D] placeholder-[#4D3A4D]/50 focus:border-[#BE5CA9] focus:outline-none"
            />
            <button
              type="submit"
              disabled={loading || !input.trim()}
              className="sunset-button inline-flex items-center gap-2 rounded-xl px-5 py-3 text-sm font-bold text-white disabled:cursor-not-allowed disabled:opacity-50"
            >
              <Send className="h-4 w-4" />
              <span className="hidden sm:inline">Send</span>
            </button>
          </form>
        </div>
      </div>
    </section>
  );
}
