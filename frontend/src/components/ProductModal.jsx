import React from "react";
import { MessageSquareText, PackageCheck, ShieldCheck, Star, X } from "lucide-react";
import { ProductCategoryArtwork } from "../assets/SunsetIllustrations";

export default function ProductModal({ product, onClose, onAskAboutProduct }) {
  if (!product) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-[#4D3A4D]/65 p-4 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        className="relative max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-3xl border border-[#D59CC5] bg-[#FCF8F8] p-6 shadow-sunset"
        onClick={(e) => e.stopPropagation()}
      >
        <button
          type="button"
          onClick={onClose}
          aria-label="Close product details"
          className="absolute right-4 top-4 rounded-full bg-[#EADADA] p-2 text-[#4D3A4D] transition hover:bg-[#D59CC5]"
        >
          <X className="h-4 w-4" />
        </button>

        <div className="grid gap-6 md:grid-cols-2">
          <div>
            {product.image_url ? (
              <img
                src={product.image_url}
                alt={product.name}
                className="h-56 w-full rounded-2xl border border-[#D59CC5] object-cover"
              />
            ) : (
              <ProductCategoryArtwork product={product} />
            )}

            <div className="mt-4 flex flex-wrap gap-2">
              <span className="rounded-full bg-[#4D3A4D] px-3 py-1 font-mono text-xs font-semibold text-[#EADADA]">
                ID: {product.id}
              </span>
              <span className="rounded-full border border-[#D59CC5] bg-[#EADADA]/70 px-3 py-1 text-xs font-semibold text-[#4D3A4D]">
                {product.category}
              </span>
              {product.subcategory && (
                <span className="rounded-full border border-[#D59CC5] bg-[#FCF8F8] px-3 py-1 text-xs font-medium text-[#4D3A4D]">
                  {product.subcategory}
                </span>
              )}
            </div>
          </div>

          <div className="space-y-4">
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-[#BE5CA9]">
                {product.brand || "Verified Brand"}
              </p>
              <h2 className="mt-1 font-display text-2xl font-bold text-[#4D3A4D]">
                {product.name}
              </h2>
            </div>

            <div className="flex items-center justify-between rounded-2xl border border-[#D59CC5]/60 bg-[#EADADA]/50 px-4 py-3">
              <div>
                <p className="text-[11px] font-semibold uppercase text-[#4D3A4D]/70">
                  Verified Catalogue Price
                </p>
                <p className="text-2xl font-extrabold text-[#4D3A4D]">
                  ₹{product.price_inr.toLocaleString("en-IN")}
                </p>
              </div>
              <div className="text-right">
                <div className="inline-flex items-center gap-1 text-sm font-bold text-[#4D3A4D]">
                  <Star className="h-4 w-4 fill-[#BE5CA9] text-[#BE5CA9]" />
                  {product.rating.toFixed(1)}
                </div>
                <p className="text-xs text-[#4D3A4D]/70">
                  {product.review_count} verified reviews
                </p>
              </div>
            </div>

            <div className="flex items-center gap-2 text-sm font-semibold text-[#4D3A4D]">
              <PackageCheck className="h-4 w-4 text-[#BE5CA9]" />
              <span>
                {product.stock_status}
                {product.stock > 0 ? ` (${product.stock} units available)` : ""}
              </span>
            </div>

            <p className="text-sm leading-relaxed text-[#4D3A4D]/85">
              {product.description}
            </p>

            {/* Specifications */}
            <div className="rounded-2xl border border-[#D59CC5]/50 bg-white p-3.5">
              <p className="mb-2 flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-[#4D3A4D]">
                <ShieldCheck className="h-4 w-4 text-[#BE5CA9]" />
                Verified Specifications
              </p>
              <dl className="grid grid-cols-2 gap-x-4 gap-y-1.5 text-xs">
                {product.material && (
                  <>
                    <dt className="text-[#4D3A4D]/65">Material</dt>
                    <dd className="font-semibold text-[#4D3A4D]">{product.material}</dd>
                  </>
                )}
                {product.color && (
                  <>
                    <dt className="text-[#4D3A4D]/65">Color</dt>
                    <dd className="font-semibold text-[#4D3A4D]">{product.color}</dd>
                  </>
                )}
                {product.sizes?.length > 0 && (
                  <>
                    <dt className="text-[#4D3A4D]/65">Sizes</dt>
                    <dd className="font-semibold text-[#4D3A4D]">
                      {product.sizes.join(", ")}
                    </dd>
                  </>
                )}
                {Object.entries(product.specs || {}).map(([k, v]) => (
                  <React.Fragment key={k}>
                    <dt className="text-[#4D3A4D]/65">{k}</dt>
                    <dd className="font-semibold text-[#4D3A4D]">{String(v)}</dd>
                  </React.Fragment>
                ))}
              </dl>
            </div>

            <button
              type="button"
              onClick={() => {
                onAskAboutProduct(product);
                onClose();
              }}
              className="sunset-button flex w-full items-center justify-center gap-2 rounded-xl px-5 py-3 text-sm font-bold text-white"
            >
              <MessageSquareText className="h-4 w-4" />
              Ask TrustCart AI about {product.id}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
