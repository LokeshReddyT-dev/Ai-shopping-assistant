import React from "react";
import { MessageCircleQuestion, SearchCheck, ShieldCheck } from "lucide-react";

const STEPS = [
  {
    step: "01",
    title: "Ask",
    description:
      "Describe what you are looking for in natural language—even short, ungrammatical, or Hinglish queries with budget or material preferences.",
    icon: MessageCircleQuestion,
  },
  {
    step: "02",
    title: "Discover",
    description:
      "AI searches the verified 5,000-product catalogue using dense embeddings, FAISS vector indexing, and strict attribute filters.",
    icon: SearchCheck,
  },
  {
    step: "03",
    title: "Trust",
    description:
      "Receive honest, validated answers with exact Product IDs, ₹ prices, stock counts, or Policy Section citations—zero fabrication.",
    icon: ShieldCheck,
  },
];

export default function HowItWorks() {
  return (
    <section
      id="how-it-works"
      className="border-y border-[#D59CC5]/50 bg-[#FCF8F8] py-16"
    >
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-2xl text-center">
          <span className="inline-block rounded-full bg-[#EADADA] px-4 py-1 text-xs font-bold uppercase tracking-wider text-[#BE5CA9]">
            Simple & Transparent
          </span>
          <h2 className="mt-3 font-display text-3xl font-bold text-[#4D3A4D] sm:text-4xl">
            How TrustCart Works
          </h2>
          <p className="mt-2 text-sm text-[#4D3A4D]/75">
            Every query goes through semantic retrieval and a strict verification layer before an answer is shown.
          </p>
        </div>

        <div className="mt-12 grid gap-6 md:grid-cols-3">
          {STEPS.map((item) => {
            const Icon = item.icon;
            return (
              <div
                key={item.step}
                className="group relative rounded-3xl border border-[#D59CC5]/70 bg-[#EADADA]/45 p-7 shadow-card transition-all hover:-translate-y-1 hover:border-[#BE5CA9] hover:bg-white hover:shadow-sunset"
              >
                <div className="mb-5 flex items-center justify-between">
                  <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#BE5CA9] text-white shadow-md transition-transform group-hover:scale-105">
                    <Icon className="h-6 w-6" />
                  </div>
                  <span className="font-display text-3xl font-bold text-[#D59CC5]">
                    {item.step}
                  </span>
                </div>
                <h3 className="font-display text-xl font-bold text-[#4D3A4D]">
                  {item.title}
                </h3>
                <p className="mt-2 text-sm leading-relaxed text-[#4D3A4D]/80">
                  {item.description}
                </p>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
