import React, { useState } from "react";
import { Menu, Search, ShieldCheck, ShoppingBag, X } from "lucide-react";

export default function Navbar({ onSearchSubmit, onOpenEval }) {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);
  const [query, setQuery] = useState("");

  const handleSearch = (e) => {
    e.preventDefault();
    if (!query.trim()) return;
    onSearchSubmit(query.trim());
    setSearchOpen(false);
    setMobileOpen(false);
  };

  const navLinks = [
    { label: "Home", href: "#home" },
    { label: "Explore Products", href: "#explore" },
    { label: "AI Shopping Assistant", href: "#assistant" },
    { label: "About", href: "#trust" },
  ];

  return (
    <header className="sticky top-0 z-40 border-b border-[#D59CC5]/50 bg-[#4D3A4D]/95 text-[#EADADA] shadow-sm backdrop-blur-md">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6 lg:px-8">
        {/* Brand Logo */}
        <a href="#home" className="group flex items-center gap-2.5">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#BE5CA9] text-white shadow-md transition-transform group-hover:scale-105">
            <ShoppingBag className="h-5 w-5" />
          </div>
          <div>
            <div className="flex items-center gap-1.5 font-display text-xl font-bold tracking-tight text-[#EADADA]">
              TrustCart
              <ShieldCheck className="h-4 w-4 text-[#D59CC5]" />
            </div>
            <p className="text-[10px] font-medium uppercase tracking-widest text-[#D59CC5]">
              Honest AI Shopping
            </p>
          </div>
        </a>

        {/* Desktop Nav */}
        <nav className="hidden items-center gap-7 md:flex">
          {navLinks.map((link) => (
            <a
              key={link.href}
              href={link.href}
              className="text-sm font-medium text-[#EADADA]/90 transition-colors hover:text-[#D59CC5]"
            >
              {link.label}
            </a>
          ))}
          <a
            href="#evaluation"
            onClick={onOpenEval}
            className="rounded-full border border-[#D59CC5]/40 bg-[#BE5CA9]/20 px-3 py-1 text-xs font-semibold text-[#EADADA] transition hover:bg-[#BE5CA9]"
          >
            Evaluation
          </a>
        </nav>

        {/* Actions */}
        <div className="flex items-center gap-2">
          {searchOpen ? (
            <form onSubmit={handleSearch} className="hidden items-center gap-1.5 sm:flex">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search products or ask AI..."
                autoFocus
                className="w-52 rounded-full border border-[#D59CC5]/60 bg-[#3A2B3A] px-3.5 py-1.5 text-xs text-[#EADADA] placeholder-[#D59CC5]/70 focus:border-[#BE5CA9] focus:outline-none"
              />
              <button
                type="button"
                onClick={() => setSearchOpen(false)}
                aria-label="Close search"
                className="rounded-full p-1.5 text-[#D59CC5] hover:bg-[#664E66]"
              >
                <X className="h-4 w-4" />
              </button>
            </form>
          ) : (
            <button
              type="button"
              onClick={() => setSearchOpen(true)}
              aria-label="Open search"
              className="flex h-9 w-9 items-center justify-center rounded-full border border-[#D59CC5]/35 bg-[#664E66]/50 text-[#EADADA] transition hover:border-[#BE5CA9] hover:bg-[#BE5CA9]"
            >
              <Search className="h-4 w-4" />
            </button>
          )}

          <button
            type="button"
            onClick={() => setMobileOpen((prev) => !prev)}
            aria-label="Toggle navigation menu"
            className="flex h-9 w-9 items-center justify-center rounded-lg border border-[#D59CC5]/35 text-[#EADADA] md:hidden"
          >
            {mobileOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
          </button>
        </div>
      </div>

      {/* Mobile Navigation Drawer */}
      {mobileOpen && (
        <div className="border-t border-[#D59CC5]/30 bg-[#3A2B3A] px-4 py-4 md:hidden">
          <form onSubmit={handleSearch} className="mb-4 flex gap-2">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search products or ask AI..."
              className="flex-1 rounded-full border border-[#D59CC5]/50 bg-[#4D3A4D] px-4 py-2 text-sm text-[#EADADA] placeholder-[#D59CC5]/70 focus:outline-none"
            />
            <button
              type="submit"
              className="rounded-full bg-[#BE5CA9] px-4 py-2 text-xs font-semibold text-white"
            >
              Go
            </button>
          </form>
          <div className="flex flex-col gap-3">
            {navLinks.map((link) => (
              <a
                key={link.href}
                href={link.href}
                onClick={() => setMobileOpen(false)}
                className="rounded-lg px-2 py-1.5 text-sm font-medium text-[#EADADA] hover:bg-[#4D3A4D]"
              >
                {link.label}
              </a>
            ))}
            <a
              href="#evaluation"
              onClick={() => setMobileOpen(false)}
              className="rounded-lg px-2 py-1.5 text-sm font-medium text-[#D59CC5] hover:bg-[#4D3A4D]"
            >
              Evaluation Dashboard
            </a>
          </div>
        </div>
      )}
    </header>
  );
}
