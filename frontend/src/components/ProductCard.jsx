import React from "react";
import { Eye, PackageCheck, PackageX, Star } from "lucide-react";
import { ProductCategoryArtwork } from "../assets/SunsetIllustrations";

export default function ProductCard({ product, onViewDetails }) {
  const isOut = product.stock <= 0 || product.stock_status === "Out of Stock";
  const isLow = product.stock > 0 && product.stock_status === "Low Stock";

  return (
    <article className="group flex flex-col justify-between rounded-2xl border border-[#D59CC5] bg-[#FCF8F8] p-4 shadow-card transition-all duration-200 hover:-translate-y-1 hover:border-[#BE5CA9] hover:shadow-sunset">
      <div>
        {/* Product Image or Clean Sunset Category Artwork */}
        <div className="relative mb-3.5">
          {product.image_url ? (
            <img
              src={product.image_url}
              alt={product.name}
              className="h-44 w-full rounded-xl border border-[#D59CC5]/50 object-cover"
            />
          ) : (
            <ProductCategoryArtwork product={product} />
          )}

          {/* Category pill */}
          <span className="absolute left-2.5 top-2.5 rounded-full bg-[#4D3A4D]/90 px-2.5 py-0.5 text-[11px] font-semibold text-[#EADADA] backdrop-blur">
            {product.category}
          </span>
        </div>

        {/* Product ID & Rating */}
        <div className="mb-1.5 flex items-center justify-between gap-2">
          <span className="rounded-md bg-[#EADADA] px-2 py-0.5 font-mono text-[11px] font-semibold text-[#4D3A4D]">
            {product.id}
          </span>
          <span className="inline-flex items-center gap-1 text-xs font-semibold text-[#4D3A4D]">
            <Star className="h-3.5 w-3.5 fill-[#BE5CA9] text-[#BE5CA9]" />
            {product.rating.toFixed(1)}
            <span className="text-[11px] font-normal text-[#4D3A4D]/65">
              ({product.review_count})
            </span>
          </span>
        </div>

        {/* Product Name */}
        <h3 className="line-clamp-2 min-h-[2.75rem] text-sm font-bold leading-snug text-[#4D3A4D] group-hover:text-[#BE5CA9]">
          {product.name}
        </h3>

        {/* Brand & Material */}
        <p className="mt-1 truncate text-xs text-[#4D3A4D]/70">
          {product.brand} {product.material ? `· ${product.material}` : ""}
        </p>
      </div>

      {/* Price, Stock & Action */}
      <div className="mt-4 border-t border-[#D59CC5]/40 pt-3">
        <div className="mb-3 flex items-center justify-between gap-2">
          <div className="text-lg font-extrabold text-[#4D3A4D]">
            ₹{product.price_inr.toLocaleString("en-IN")}
          </div>
          <span
            className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
              isOut
                ? "bg-[#4D3A4D] text-[#EADADA]"
                : isLow
                ? "border border-[#BE5CA9] bg-[#D59CC5]/35 text-[#4D3A4D]"
                : "bg-[#EADADA] text-[#4D3A4D]"
            }`}
          >
            {isOut ? (
              <PackageX className="h-3 w-3 text-[#D59CC5]" />
            ) : (
              <PackageCheck className="h-3 w-3 text-[#BE5CA9]" />
            )}
            {product.stock_status}
          </span>
        </div>

        <button
          type="button"
          onClick={() => onViewDetails(product)}
          className="sunset-button flex w-full items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-xs font-bold text-white"
        >
          <Eye className="h-3.5 w-3.5" />
          View Details
        </button>
      </div>
    </article>
  );
}
