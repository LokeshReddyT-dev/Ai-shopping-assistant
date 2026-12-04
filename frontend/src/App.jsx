import React, { useEffect, useState } from "react";
import { fetchHealth, fetchPolicySections } from "./api/client";
import Navbar from "./components/Navbar";
import Hero from "./components/Hero";
import ChatAssistant from "./components/ChatAssistant";
import ProductDiscovery from "./components/ProductDiscovery";
import HowItWorks from "./components/HowItWorks";
import TrustSection from "./components/TrustSection";
import EvaluationDashboard from "./components/EvaluationDashboard";
import Footer from "./components/Footer";
import ProductModal from "./components/ProductModal";
import PolicyModal from "./components/PolicyModal";

export default function App() {
  const [totalProducts, setTotalProducts] = useState(5000);
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [policySections, setPolicySections] = useState(null);
  const [highlightedSection, setHighlightedSection] = useState(null);
  const [queuedAIQuery, setQueuedAIQuery] = useState("");
  const [externalSearch, setExternalSearch] = useState("");

  useEffect(() => {
    fetchHealth()
      .then((h) => {
        if (h?.products_loaded) setTotalProducts(h.products_loaded);
      })
      .catch(() => {});
  }, []);

  const scrollToSection = (id) => {
    const el = document.getElementById(id);
    if (el) el.scrollIntoView({ behavior: "smooth" });
  };

  const handleAskAI = (query) => {
    setQueuedAIQuery(query);
    scrollToSection("assistant");
  };

  const handleNavbarSearch = (query) => {
    setExternalSearch(query);
    scrollToSection("explore");
  };

  const handleOpenPolicy = async (sectionId = null) => {
    setHighlightedSection(sectionId);
    try {
      const sections = await fetchPolicySections();
      setPolicySections(sections);
    } catch {
      setPolicySections([]);
    }
  };

  const handleAskAboutProduct = (product) => {
    handleAskAI(`Tell me verified details, price, and stock for ${product.id}`);
  };

  return (
    <div className="min-h-screen bg-[#EADADA] text-[#4D3A4D]">
      <Navbar
        onSearchSubmit={handleNavbarSearch}
        onOpenEval={() => scrollToSection("evaluation")}
      />

      <main>
        <Hero onAskAI={handleAskAI} totalProducts={totalProducts} />

        <ChatAssistant
          queuedQuery={queuedAIQuery}
          onClearQueuedQuery={() => setQueuedAIQuery("")}
          onSelectProduct={(p) => setSelectedProduct(p)}
          onOpenPolicySection={(secId) => handleOpenPolicy(secId)}
        />

        <ProductDiscovery
          externalSearch={externalSearch}
          onClearExternalSearch={() => setExternalSearch("")}
          onSelectProduct={(p) => setSelectedProduct(p)}
        />

        <HowItWorks />

        <TrustSection onOpenPolicy={() => handleOpenPolicy(null)} />

        <EvaluationDashboard />
      </main>

      <Footer onOpenPolicy={() => handleOpenPolicy(null)} />

      <ProductModal
        product={selectedProduct}
        onClose={() => setSelectedProduct(null)}
        onAskAboutProduct={handleAskAboutProduct}
      />

      <PolicyModal
        sections={policySections}
        highlightedSection={highlightedSection}
        onClose={() => setPolicySections(null)}
      />
    </div>
  );
}
