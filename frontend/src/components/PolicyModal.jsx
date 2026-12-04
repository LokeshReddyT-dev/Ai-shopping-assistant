import React from "react";
import { FileText, ShieldCheck, X } from "lucide-react";

export default function PolicyModal({ sections, highlightedSection, onClose }) {
  if (!sections) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-[#4D3A4D]/65 p-4 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        className="relative max-h-[88vh] w-full max-w-3xl overflow-y-auto rounded-3xl border border-[#D59CC5] bg-[#FCF8F8] p-6 shadow-sunset"
        onClick={(e) => e.stopPropagation()}
      >
        <button
          type="button"
          onClick={onClose}
          aria-label="Close policy document"
          className="absolute right-4 top-4 rounded-full bg-[#EADADA] p-2 text-[#4D3A4D] transition hover:bg-[#D59CC5]"
        >
          <X className="h-4 w-4" />
        </button>

        <div className="mb-6 flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#BE5CA9] text-white">
            <FileText className="h-5 w-5" />
          </div>
          <div>
            <h2 className="font-display text-2xl font-bold text-[#4D3A4D]">
              Official Store & AI Policy
            </h2>
            <p className="text-xs text-[#4D3A4D]/70">
              Single source of truth for Returns, Shipping, Warranty & Grounding
            </p>
          </div>
        </div>

        <div className="space-y-3">
          {sections.map((sec) => {
            const isHighlighted =
              highlightedSection &&
              sec.section_id.toLowerCase() === highlightedSection.toLowerCase();
            return (
              <div
                key={sec.section_id}
                className={`rounded-2xl border p-4 transition ${
                  isHighlighted
                    ? "border-[#BE5CA9] bg-[#EADADA] shadow-card"
                    : "border-[#D59CC5]/60 bg-white"
                }`}
              >
                <div className="mb-1.5 flex flex-wrap items-center gap-2">
                  <span className="inline-flex items-center gap-1 rounded-full bg-[#4D3A4D] px-2.5 py-0.5 text-[11px] font-semibold text-[#EADADA]">
                    <ShieldCheck className="h-3 w-3 text-[#D59CC5]" />
                    {sec.section_id}
                  </span>
                  <h3 className="text-sm font-bold text-[#4D3A4D]">{sec.title}</h3>
                  {sec.parent_section && (
                    <span className="text-[11px] text-[#BE5CA9]">
                      · {sec.parent_section}
                    </span>
                  )}
                </div>
                <p className="text-sm leading-relaxed text-[#4D3A4D]/85">
                  {sec.content}
                </p>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
