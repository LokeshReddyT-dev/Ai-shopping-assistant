import React, { useEffect, useState } from "react";
import {
  ChevronLeft,
  ChevronRight,
  Filter,
  Search,
  SlidersHorizontal,
} from "lucide-react";
import { fetchProducts } from "../api/client";
import ProductCard from "./ProductCard";

export default function ProductDiscovery({
  externalSearch,
  onClearExternalSearch,
  onSelectProduct,
}) {
  const [items, setItems] = useState([]);
  const [categories, setCategories] = useState([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);

  const [q, setQ] = useState("");
  const [category, setCategory] = useState("All");
  const [minPrice, setMinPrice] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [minRating, setMinRating] = useState("");
  const [availability, setAvailability] = useState("all");
  const [sort, setSort] = useState("rating_desc");

  const pageSize = 12;

  useEffect(() => {
    if (externalSearch) {
      setQ(externalSearch);
      setPage(1);
      onClearExternalSearch();
    }
  }, [externalSearch]);

  useEffect(() => {
    let active = true;
    setLoading(true);
    fetchProducts({
      q,
      category,
      min_price: minPrice || undefined,
      max_price: maxPrice || undefined,
      min_rating: minRating || undefined,
      availability,
      sort,
      page,
      page_size: pageSize,
    })
      .then((res) => {
        if (!active) return;
        setItems(res.items || []);
        setTotal(res.total || 0);
        if (res.categories?.length) setCategories(res.categories);
      })
      .catch(() => {
        if (!active) return;
        setItems([]);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [q, category, minPrice, maxPrice, minRating, availability, sort, page]);

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  const resetFilters = () => {
    setQ("");
    setCategory("All");
    setMinPrice("");
    setMaxPrice("");
    setMinRating("");
    setAvailability("all");
    setSort("rating_desc");
    setPage(1);
  };

  return (
    <section id="explore" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
      <div className="mb-8 flex flex-col justify-between gap-4 md:flex-row md:items-end">
        <div>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-[#D59CC5]/40 px-3.5 py-1 text-xs font-bold uppercase tracking-wider text-[#4D3A4D]">
            <SlidersHorizontal className="h-3.5 w-3.5 text-[#BE5CA9]" />
            Verified Product Catalogue
          </span>
          <h2 className="mt-2 font-display text-3xl font-bold text-[#4D3A4D] sm:text-4xl">
            Explore Products
          </h2>
          <p className="mt-1 text-sm text-[#4D3A4D]/75">
            Showing {items.length} of {total.toLocaleString("en-IN")} verified products with real-time filtering.
          </p>
        </div>

        <button
          type="button"
          onClick={resetFilters}
          className="inline-flex items-center gap-1.5 self-start rounded-xl border border-[#D59CC5] bg-[#FCF8F8] px-4 py-2 text-xs font-bold text-[#4D3A4D] transition hover:border-[#BE5CA9] hover:bg-[#EADADA]"
        >
          <Filter className="h-3.5 w-3.5 text-[#BE5CA9]" />
          Reset All Filters
        </button>
      </div>

      {/* Filter Panel */}
      <div className="mb-8 rounded-3xl border border-[#D59CC5] bg-[#FCF8F8] p-5 shadow-card">
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-6">
          {/* Keyword Search */}
          <div className="lg:col-span-2">
            <label className="mb-1 block text-xs font-bold text-[#4D3A4D]">
              Search Catalogue
            </label>
            <div className="flex items-center gap-2 rounded-xl border border-[#D59CC5] bg-white px-3 py-2">
              <Search className="h-4 w-4 text-[#BE5CA9]" />
              <input
                type="text"
                value={q}
                onChange={(e) => {
                  setQ(e.target.value);
                  setPage(1);
                }}
                placeholder="Name, ID (TC-10001), material..."
                className="w-full bg-transparent text-xs text-[#4D3A4D] focus:outline-none"
              />
            </div>
          </div>

          {/* Category */}
          <div>
            <label className="mb-1 block text-xs font-bold text-[#4D3A4D]">
              Category
            </label>
            <select
              value={category}
              onChange={(e) => {
                setCategory(e.target.value);
                setPage(1);
              }}
              className="w-full rounded-xl border border-[#D59CC5] bg-white px-3 py-2 text-xs font-medium text-[#4D3A4D] focus:border-[#BE5CA9] focus:outline-none"
            >
              <option value="All">All Categories</option>
              {categories.map((cat) => (
                <option key={cat} value={cat}>
                  {cat}
                </option>
              ))}
            </select>
          </div>

          {/* Price Range */}
          <div>
            <label className="mb-1 block text-xs font-bold text-[#4D3A4D]">
              Price Range (₹)
            </label>
            <div className="flex items-center gap-1.5">
              <input
                type="number"
                min="0"
                value={minPrice}
                onChange={(e) => {
                  setMinPrice(e.target.value);
                  setPage(1);
                }}
                placeholder="Min"
                className="w-1/2 rounded-xl border border-[#D59CC5] bg-white px-2.5 py-2 text-xs text-[#4D3A4D] focus:border-[#BE5CA9] focus:outline-none"
              />
              <input
                type="number"
                min="0"
                value={maxPrice}
                onChange={(e) => {
                  setMaxPrice(e.target.value);
                  setPage(1);
                }}
                placeholder="Max"
                className="w-1/2 rounded-xl border border-[#D59CC5] bg-white px-2.5 py-2 text-xs text-[#4D3A4D] focus:border-[#BE5CA9] focus:outline-none"
              />
            </div>
          </div>

          {/* Rating */}
          <div>
            <label className="mb-1 block text-xs font-bold text-[#4D3A4D]">
              Minimum Rating
            </label>
            <select
              value={minRating}
              onChange={(e) => {
                setMinRating(e.target.value);
                setPage(1);
              }}
              className="w-full rounded-xl border border-[#D59CC5] bg-white px-3 py-2 text-xs font-medium text-[#4D3A4D] focus:border-[#BE5CA9] focus:outline-none"
            >
              <option value="">Any Rating</option>
              <option value="4.5">4.5★ & above</option>
              <option value="4.0">4.0★ & above</option>
              <option value="3.5">3.5★ & above</option>
            </select>
          </div>

          {/* Availability + Sort */}
          <div>
            <label className="mb-1 block text-xs font-bold text-[#4D3A4D]">
              Availability
            </label>
            <select
              value={availability}
              onChange={(e) => {
                setAvailability(e.target.value);
                setPage(1);
              }}
              className="w-full rounded-xl border border-[#D59CC5] bg-white px-3 py-2 text-xs font-medium text-[#4D3A4D] focus:border-[#BE5CA9] focus:outline-none"
            >
              <option value="all">All Stock Statuses</option>
              <option value="in_stock">In Stock Only</option>
              <option value="low_stock">Low Stock</option>
              <option value="out_of_stock">Out of Stock</option>
            </select>
          </div>
        </div>

        {/* Quick Price Presets & Sort */}
        <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-[#D59CC5]/40 pt-3">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-semibold text-[#4D3A4D]/75">Quick Price:</span>
            {[
              { label: "Under ₹1,000", min: "", max: "1000" },
              { label: "Under ₹2,000", min: "", max: "2000" },
              { label: "₹2,000 – ₹5,000", min: "2000", max: "5000" },
              { label: "Above ₹5,000", min: "5000", max: "" },
            ].map((preset) => (
              <button
                key={preset.label}
                type="button"
                onClick={() => {
                  setMinPrice(preset.min);
                  setMaxPrice(preset.max);
                  setPage(1);
                }}
                className="rounded-full border border-[#D59CC5] bg-[#EADADA]/55 px-3 py-1 text-[11px] font-semibold text-[#4D3A4D] transition hover:border-[#BE5CA9] hover:bg-[#BE5CA9] hover:text-white"
              >
                {preset.label}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-2">
            <span className="text-xs font-semibold text-[#4D3A4D]/75">Sort:</span>
            <select
              value={sort}
              onChange={(e) => setSort(e.target.value)}
              className="rounded-xl border border-[#D59CC5] bg-white px-3 py-1.5 text-xs font-semibold text-[#4D3A4D] focus:outline-none"
            >
              <option value="rating_desc">Highest Rated</option>
              <option value="price_asc">Price: Low to High</option>
              <option value="price_desc">Price: High to Low</option>
            </select>
          </div>
        </div>
      </div>

      {/* Product Grid */}
      {loading ? (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {Array.from({ length: 8 }).map((_, idx) => (
            <div
              key={idx}
              className="h-80 animate-pulse rounded-2xl border border-[#D59CC5]/50 bg-[#FCF8F8] p-4"
            >
              <div className="h-44 rounded-xl bg-[#EADADA]" />
              <div className="mt-4 h-4 w-2/3 rounded bg-[#D59CC5]/40" />
              <div className="mt-2 h-4 w-1/2 rounded bg-[#D59CC5]/30" />
            </div>
          ))}
        </div>
      ) : items.length === 0 ? (
        <div className="rounded-3xl border border-[#D59CC5] bg-[#FCF8F8] p-12 text-center shadow-card">
          <p className="font-display text-xl font-bold text-[#4D3A4D]">
            No verified products match those filters.
          </p>
          <p className="mt-2 text-sm text-[#4D3A4D]/70">
            Try widening your price range or resetting category filters.
          </p>
          <button
            type="button"
            onClick={resetFilters}
            className="sunset-button mt-5 rounded-xl px-5 py-2.5 text-xs font-bold text-white"
          >
            Reset Filters
          </button>
        </div>
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {items.map((product) => (
            <ProductCard
              key={product.id}
              product={product}
              onViewDetails={onSelectProduct}
            />
          ))}
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="mt-8 flex items-center justify-center gap-3">
          <button
            type="button"
            disabled={page <= 1}
            onClick={() => setPage((p) => Math.max(1, p - 1))}
            className="inline-flex items-center gap-1 rounded-xl border border-[#D59CC5] bg-[#FCF8F8] px-4 py-2 text-xs font-bold text-[#4D3A4D] transition hover:bg-[#EADADA] disabled:opacity-45"
          >
            <ChevronLeft className="h-4 w-4" />
            Prev
          </button>
          <span className="rounded-full bg-[#4D3A4D] px-4 py-1.5 text-xs font-bold text-[#EADADA]">
            Page {page} of {totalPages}
          </span>
          <button
            type="button"
            disabled={page >= totalPages}
            onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
            className="inline-flex items-center gap-1 rounded-xl border border-[#D59CC5] bg-[#FCF8F8] px-4 py-2 text-xs font-bold text-[#4D3A4D] transition hover:bg-[#EADADA] disabled:opacity-45"
          >
            Next
            <ChevronRight className="h-4 w-4" />
          </button>
        </div>
      )}
    </section>
  );
}
