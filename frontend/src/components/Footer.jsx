import React from "react";
import { Mail, ShieldCheck, ShoppingBag } from "lucide-react";

export default function Footer({ onOpenPolicy }) {
  return (
    <footer className="border-t border-[#D59CC5]/40 bg-[#4D3A4D] text-[#EADADA]">
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="grid gap-8 md:grid-cols-4">
          {/* Branding */}
          <div className="md:col-span-2">
            <div className="flex items-center gap-2.5">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#BE5CA9] text-white">
                <ShoppingBag className="h-5 w-5" />
              </div>
              <div>
                <div className="flex items-center gap-1.5 font-display text-xl font-bold text-white">
                  TrustCart
                  <ShieldCheck className="h-4 w-4 text-[#D59CC5]" />
                </div>
                <p className="text-xs text-[#D59CC5]">
                  AI Shopping Assistant That Doesn&apos;t Lie
                </p>
              </div>
            </div>
            <p className="mt-4 max-w-md text-xs leading-relaxed text-[#EADADA]/80">
              Built with a strict zero-fabrication architecture: every product detail, price in ₹, stock status, and store policy answer is verified against our ground-truth catalogue and official policy document.
            </p>
          </div>

          {/* Navigation */}
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-[#D59CC5]">
              Platform
            </h4>
            <ul className="mt-3 space-y-2 text-xs">
              <li>
                <a href="#trust" className="hover:text-[#D59CC5]">
                  About
                </a>
              </li>
              <li>
                <a href="#assistant" className="hover:text-[#D59CC5]">
                  Shopping Assistant
                </a>
              </li>
              <li>
                <a href="#explore" className="hover:text-[#D59CC5]">
                  Explore Products
                </a>
              </li>
              <li>
                <a href="#evaluation" className="hover:text-[#D59CC5]">
                  Evaluation Dashboard
                </a>
              </li>
            </ul>
          </div>

          {/* Policy & Contact */}
          <div>
            <h4 className="text-xs font-bold uppercase tracking-wider text-[#D59CC5]">
              Trust & Contact
            </h4>
            <ul className="mt-3 space-y-2 text-xs">
              <li>
                <button
                  type="button"
                  onClick={onOpenPolicy}
                  className="text-left hover:text-[#D59CC5]"
                >
                  Privacy &amp; Store Policy
                </button>
              </li>
              <li className="flex items-center gap-1.5 text-[#EADADA]/85">
                <Mail className="h-3.5 w-3.5 text-[#BE5CA9]" />
                <span>support@trustcart.ai</span>
              </li>
              <li className="text-[#EADADA]/70">
                Bengaluru, India · Verified Catalogue v1.0
              </li>
            </ul>
          </div>
        </div>

        <div className="mt-10 flex flex-col items-center justify-between gap-3 border-t border-[#D59CC5]/25 pt-6 text-xs text-[#EADADA]/70 sm:flex-row">
          <p>© {new Date().getFullYear()} TrustCart. All rights reserved.</p>
          <p>Designed in Vibrant Sunset · Strictly Grounded AI Commerce</p>
        </div>
      </div>
    </footer>
  );
}
