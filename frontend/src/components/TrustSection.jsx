import React from "react";
import {
  BadgeCheck,
  BookCheck,
  FileText,
  HelpCircle,
  Lock,
  ShieldAlert,
} from "lucide-react";

const PILLARS = [
  {
    title: "Verified Product Information",
    desc: "All names, ratings, specifications, and stock counts come directly from the active JSON/CSV catalogue.",
    icon: BadgeCheck,
  },
  {
    title: "Honest AI Responses",
    desc: "When an item isn't in our catalogue, TrustCart AI explicitly refuses instead of inventing plausible details.",
    icon: ShieldAlert,
  },
  {
    title: "Source Citations",
    desc: "Every product claim cites an exact Product ID (e.g. TC-10001) and every policy answer cites its Policy Section.",
    icon: BookCheck,
  },
  {
    title: "Smart Clarification",
    desc: "If multiple products match an ambiguous query like 'blue running shoe', AI asks which specific model you mean.",
    icon: HelpCircle,
  },
  {
    title: "No Fabricated Prices",
    desc: "Our validation layer inspects every ₹ figure against retrieved records and blocks any unverified price.",
    icon: Lock,
  },
];

export default function TrustSection({ onOpenPolicy }) {
  return (
    <section
      id="trust"
      className="sunset-gradient relative overflow-hidden py-16 text-[#EADADA]"
    >
      <div className="pointer-events-none absolute -right-24 top-0 h-72 w-72 rounded-full bg-[#D59CC5]/20 blur-3xl" />

      <div className="relative mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col justify-between gap-6 md:flex-row md:items-end">
          <div className="max-w-2xl">
            <span className="inline-block rounded-full border border-[#D59CC5]/50 bg-[#4D3A4D]/60 px-4 py-1 text-xs font-bold uppercase tracking-wider text-[#D59CC5]">
              Built on Verifiable Truth
            </span>
            <h2 className="mt-3 font-display text-3xl font-bold text-white sm:text-4xl">
              Trust & Reliability Architecture
            </h2>
            <p className="mt-2 text-sm leading-relaxed text-[#EADADA]/85">
              Unlike generic shopping chatbots that guess prices or invent stock availability, TrustCart enforces strict grounding and validation on every turn.
            </p>
          </div>

          <button
            type="button"
            onClick={onOpenPolicy}
            className="inline-flex items-center gap-2 self-start rounded-xl bg-[#EADADA] px-5 py-3 text-xs font-bold text-[#4D3A4D] shadow-md transition hover:bg-white"
          >
            <FileText className="h-4 w-4 text-[#BE5CA9]" />
            Read Verified Store Policy
          </button>
        </div>

        <div className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-5">
          {PILLARS.map((pillar) => {
            const Icon = pillar.icon;
            return (
              <div
                key={pillar.title}
                className="flex flex-col rounded-2xl border border-[#D59CC5]/40 bg-[#4D3A4D]/65 p-5 backdrop-blur transition hover:-translate-y-1 hover:border-[#D59CC5] hover:bg-[#4D3A4D]/85"
              >
                <div className="mb-4 flex h-11 w-11 items-center justify-center rounded-xl bg-[#BE5CA9] text-white shadow">
                  <Icon className="h-5 w-5" />
                </div>
                <h3 className="text-base font-bold text-white">{pillar.title}</h3>
                <p className="mt-2 text-xs leading-relaxed text-[#EADADA]/85">
                  {pillar.desc}
                </p>
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}
