import React from "react";
import {
  BookOpen,
  Dumbbell,
  Footprints,
  Headphones,
  Home,
  Shirt,
  Sparkles,
  Watch,
} from "lucide-react";

export function HeroIllustration() {
  return (
    <div className="relative mx-auto w-full max-w-md select-none">
      {/* Ambient sunset glow */}
      <div
        className="absolute -inset-4 rounded-[2.5rem] opacity-55 blur-2xl"
        style={{
          background:
            "radial-gradient(circle at 30% 30%, #D59CC5 0%, #BE5CA9 50%, #4D3A4D 100%)",
        }}
      />

      <div className="relative rounded-[2rem] border border-[#D59CC5]/50 bg-[#FCF8F8]/95 p-6 shadow-sunset backdrop-blur">
        <svg
          viewBox="0 0 400 300"
          className="h-auto w-full"
          role="img"
          aria-label="TrustCart verified shopping assistant illustration"
        >
          <defs>
            <linearGradient id="sunsetBagGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#4D3A4D" />
              <stop offset="55%" stopColor="#BE5CA9" />
              <stop offset="100%" stopColor="#D59CC5" />
            </linearGradient>
            <linearGradient id="cardSoftGrad" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#EADADA" />
              <stop offset="100%" stopColor="#D59CC5" stopOpacity="0.45" />
            </linearGradient>
          </defs>

          {/* Soft sunset sky arcs */}
          <circle cx="205" cy="148" r="112" fill="url(#cardSoftGrad)" />
          <circle cx="205" cy="148" r="82" fill="#EADADA" opacity="0.7" />

          {/* Shopping bag body */}
          <path
            d="M142 108 H268 L280 242 C281 251 274 258 265 258 H145 C136 258 129 251 130 242 Z"
            fill="url(#sunsetBagGrad)"
          />
          {/* Bag handles */}
          <path
            d="M170 112 V86 C170 67 185 54 205 54 C225 54 240 67 240 86 V112"
            fill="none"
            stroke="#4D3A4D"
            strokeWidth="10"
            strokeLinecap="round"
          />
          {/* Bag inner fold highlight */}
          <path
            d="M156 126 H254"
            stroke="#EADADA"
            strokeWidth="3"
            strokeLinecap="round"
            opacity="0.65"
          />

          {/* Verified checkmark emblem on bag */}
          <circle cx="205" cy="184" r="32" fill="#EADADA" />
          <path
            d="M191 184 L201 194 L221 174"
            fill="none"
            stroke="#BE5CA9"
            strokeWidth="6"
            strokeLinecap="round"
            strokeLinejoin="round"
          />

          {/* Floating Verified Price Tag */}
          <g transform="translate(26, 62)">
            <rect
              x="0"
              y="0"
              width="126"
              height="56"
              rx="14"
              fill="#FFFFFF"
              stroke="#D59CC5"
              strokeWidth="2"
            />
            <circle cx="20" cy="28" r="9" fill="#BE5CA9" opacity="0.2" />
            <circle cx="20" cy="28" r="4" fill="#BE5CA9" />
            <text x="36" y="25" fill="#4D3A4D" fontSize="11" fontWeight="700">
              ID: TC-10004
            </text>
            <text x="36" y="42" fill="#BE5CA9" fontSize="13" fontWeight="700">
              ₹899 · Verified
            </text>
          </g>

          {/* Floating Citation Card */}
          <g transform="translate(248, 178)">
            <rect
              x="0"
              y="0"
              width="136"
              height="62"
              rx="14"
              fill="#4D3A4D"
            />
            <text x="14" y="24" fill="#D59CC5" fontSize="10" fontWeight="600">
              POLICY CITATION
            </text>
            <text x="14" y="43" fill="#EADADA" fontSize="12" fontWeight="700">
              Section 1.1 · 15-Day
            </text>
          </g>

          {/* Floating AI Spark Bubble */}
          <g transform="translate(256, 36)">
            <rect
              x="0"
              y="0"
              width="116"
              height="44"
              rx="22"
              fill="#BE5CA9"
            />
            <text x="18" y="26" fill="#FFFFFF" fontSize="12" fontWeight="700">
              Zero Fabrication
            </text>
          </g>
        </svg>
      </div>
    </div>
  );
}

const CATEGORY_ICON_MAP = {
  Apparel: Shirt,
  Footwear: Footprints,
  Electronics: Headphones,
  "Home & Kitchen": Home,
  Accessories: Watch,
  "Beauty & Personal Care": Sparkles,
  "Fitness & Sports": Dumbbell,
  "Books & Stationery": BookOpen,
};

export function ProductCategoryArtwork({ product }) {
  const Icon = CATEGORY_ICON_MAP[product.category] || Sparkles;

  return (
    <div
      className="relative flex h-44 w-full items-center justify-center overflow-hidden rounded-xl border border-[#D59CC5]/40"
      style={{
        background:
          "linear-gradient(135deg, rgba(234,218,218,0.85) 0%, rgba(213,156,197,0.45) 55%, rgba(190,92,169,0.22) 100%)",
      }}
    >
      <div className="absolute -right-6 -top-6 h-24 w-24 rounded-full bg-[#D59CC5]/35" />
      <div className="absolute -bottom-6 -left-6 h-20 w-20 rounded-full bg-[#BE5CA9]/20" />
      <div className="relative flex flex-col items-center gap-2 text-[#4D3A4D]">
        <div className="flex h-14 w-14 items-center justify-center rounded-2xl bg-[#FCF8F8] text-[#BE5CA9] shadow-card">
          <Icon className="h-7 w-7" />
        </div>
        <span className="rounded-full bg-[#4D3A4D]/10 px-3 py-0.5 text-[11px] font-semibold tracking-wide text-[#4D3A4D]">
          {product.subcategory || product.category}
        </span>
      </div>
      {product.color && (
        <span className="absolute bottom-2.5 right-2.5 rounded-full border border-[#D59CC5]/60 bg-[#FCF8F8]/90 px-2.5 py-0.5 text-[11px] font-medium text-[#4D3A4D]">
          {product.color}
        </span>
      )}
    </div>
  );
}
