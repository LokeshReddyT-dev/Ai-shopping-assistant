const API_BASE = "/api";

async function request(path, options = {}) {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `Request failed with status ${res.status}`);
  }
  return res.json();
}

export function fetchHealth() {
  return request("/health");
}

export function fetchProducts(params = {}) {
  const sp = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== "" && v !== "All") {
      sp.set(k, String(v));
    }
  });
  return request(`/products?${sp.toString()}`);
}

export function fetchProductById(productId) {
  return request(`/products/${encodeURIComponent(productId)}`);
}

export function fetchPolicySections() {
  return request("/policy");
}

export function sendChatMessage(sessionId, message, reset = false) {
  return request("/chat", {
    method: "POST",
    body: JSON.stringify({ session_id: sessionId, message, reset }),
  });
}

export function resetChatSession(sessionId) {
  return request(`/chat/reset?session_id=${encodeURIComponent(sessionId)}`, {
    method: "POST",
  });
}

export function fetchEvaluationReport() {
  return request("/evaluate");
}

export function runEvaluationSuite() {
  return request("/evaluate/run", { method: "POST" });
}
