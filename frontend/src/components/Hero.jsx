import React, { useState } from "react";
import { ArrowRight, MessageSquareText, Search, ShieldCheck, Sparkles } from "lucide-react";
import { HeroIllustration } from "../assets/SunsetIllustrations";

export default function Hero({ onAskAI, totalProducts }) {
  const [heroQuery, setHeroQuery] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!heroQuery.trim()) return;
    onAskAI(heroQuery.trim());
    setHeroQuery("");
  };

  return (
    <section
      id="home"
      className="sunset-gradient relative overflow-hidden border-b border-[#D59CC5]/40 text-[#EADADA]"
    >
      {/* Decorative Sunset Orbs */}
      <div className="pointer-events-none absolute -left-24 top-10 h-72 w-72 rounded-full bg-[#BE5CA9]/30 blur-3xl" />
      <div className="pointer-events-none absolute -bottom-24 right-10 h-80 w-80 rounded-full bg-[#D59CC5]/25 blur-3xl" />

      <div className="relative mx-auto grid max-w-7xl items-center gap-10 px-4 py-14 sm:px-6 md:py-20 lg:grid-cols-12 lg:px-8">
        {/* Left Copy */}
        <div className="space-y-6 lg:col-span-7">
          <div className="inline-flex items-center gap-2 rounded-full border border-[#D59CC5]/50 bg-[#4D3A4D]/65 px-4 py-1.5 text-xs font-semibold tracking-wide text-[#EADADA] backdrop-blur">
            <ShieldCheck className="h-4 w-4 text-[#D59CC5]" />
            <span>
              {totalProducts ? `${totalProducts.toLocaleString("en-IN")} Verified Products` : "Verified Catalogue"} · FAISS Grounded · Zero Fabrication
            </span>
          </div>

          <h1 className="font-display text-4xl font-bold leading-tight tracking-tight text-white sm:text-5xl lg:text-6xl">
            Shop Smarter. <br />
            <span className="text-[#EADADA]">Shop Confidently.</span>
          </h1>

          <p className="max-w-xl text-base leading-relaxed text-[#EADADA]/90 sm:text-lg">
            Your AI shopping companion for honest answers, verified products, and smarter choices.
          </p>

          {/* Prominent AI Search Bar */}
          <form
            onSubmit={handleSubmit}
            className="flex flex-col gap-2.5 rounded-2xl border border-[#D59CC5]/60 bg-[#FCF8F8] p-2 shadow-sunset sm:flex-row sm:items-center"
          >
            <div className="flex flex-1 items-center gap-2.5 px-3">
              <Search className="h-5 w-5 shrink-0 text-[#BE5CA9]" />
              <input
                type="text"
                value={heroQuery}
                onChange={(e) => setHeroQuery(e.target.value)}
                placeholder="Ask AI: e.g. Find cotton T-shirts under ₹2,000 or running shoes..."
                className="w-full bg-transparent py-2 text-sm text-[#4D3A4D] placeholder-[#4D3A4D]/55 focus:outline-none"
              />
            </div>
            <button
              type="submit"
              className="sunset-button inline-flex items-center justify-center gap-2 rounded-xl px-5 py-3 text-sm font-semibold text-white"
            >
              <Sparkles className="h-4 w-4" />
              Search with AI
            </button>
          </form>

          {/* Primary Action Buttons */}
          <div className="flex flex-wrap items-center gap-4 pt-1">
            <a
              href="#explore"
              className="inline-flex items-center gap-2 rounded-xl bg-[#EADADA] px-6 py-3 text-sm font-bold text-[#4D3A4D] shadow-md transition hover:-translate-y-0.5 hover:bg-white"
            >
              Explore Products
              <ArrowRight className="h-4 w-4 text-[#BE5CA9]" />
            </a>
            <a
              href="#assistant"
              className="inline-flex items-center gap-2 rounded-xl border border-[#EADADA]/60 bg-[#4D3A4D]/45 px-6 py-3 text-sm font-semibold text-[#EADADA] backdrop-blur transition hover:bg-[#4D3A4D]/80"
            >
              <MessageSquareText className="h-4 w-4 text-[#D59CC5]" />
              Ask AI Assistant
            </a>
          </div>
        </div>

        {/* Right Illustration */}
        <div className="lg:col-span-5">
          <HeroIllustration />
        </div>
      </div>
    </section>
  );
}
