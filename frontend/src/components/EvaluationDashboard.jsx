import React, { useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  CheckCircle2,
  Clock,
  Cpu,
  Play,
  ShieldCheck,
} from "lucide-react";
import { fetchEvaluationReport, runEvaluationSuite } from "../api/client";

export default function EvaluationDashboard() {
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [filterCat, setFilterCat] = useState("All");

  useEffect(() => {
    fetchEvaluationReport()
      .then((res) => setReport(res))
      .catch(() => setReport(null))
      .finally(() => setLoading(false));
  }, []);

  const handleRunEval = async () => {
    setRunning(true);
    try {
      const res = await runEvaluationSuite();
      setReport(res);
    } finally {
      setRunning(false);
    }
  };

  const sampleCases = (report?.sample_cases || []).filter(
    (c) => filterCat === "All" || c.category === filterCat
  );

  const metrics = report
    ? [
        {
          label: "Groundedness Score",
          value: `${report.groundedness_score.toFixed(1)}%`,
          sub: `${report.total_questions} test questions audited`,
          icon: ShieldCheck,
        },
        {
          label: "Answer Helpfulness",
          value: `${report.answer_helpfulness.toFixed(1)}%`,
          sub: "Accurate discovery, policy & clarification",
          icon: CheckCircle2,
        },
        {
          label: "Refusal Accuracy",
          value: `${report.refusal_accuracy.toFixed(1)}%`,
          sub: "Honest refusal on out-of-catalogue items",
          icon: AlertTriangle,
        },
        {
          label: "Hallucinated Price Count",
          value: String(report.hallucinated_price_count),
          sub: "Unverified ₹ figures detected",
          icon: BarChart3,
        },
        {
          label: "Avg Response Latency",
          value: `${report.avg_response_latency_ms.toFixed(1)} ms`,
          sub: "FAISS retrieval + grounding check",
          icon: Clock,
        },
        {
          label: "Token Usage / Query",
          value: `${report.avg_tokens_per_query.toFixed(1)}`,
          sub: "Mean prompt + completion tokens",
          icon: Cpu,
        },
      ]
    : [];

  return (
    <section id="evaluation" className="mx-auto max-w-7xl px-4 py-16 sm:px-6 lg:px-8">
      <div className="mb-8 flex flex-col justify-between gap-4 md:flex-row md:items-end">
        <div>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-[#D59CC5]/40 px-3.5 py-1 text-xs font-bold uppercase tracking-wider text-[#4D3A4D]">
            <Activity className="h-3.5 w-3.5 text-[#BE5CA9]" />
            evaluate.py Benchmark Results
          </span>
          <h2 className="mt-2 font-display text-3xl font-bold text-[#4D3A4D] sm:text-4xl">
            Evaluation Dashboard
          </h2>
          <p className="mt-1 text-sm text-[#4D3A4D]/75">
            Live metrics computed from TrustCart&apos;s 150-question evaluation suite—never fabricated scores.
          </p>
        </div>

        <button
          type="button"
          onClick={handleRunEval}
          disabled={running}
          className="sunset-button inline-flex items-center gap-2 self-start rounded-xl px-5 py-2.5 text-xs font-bold text-white disabled:opacity-60"
        >
          <Play className="h-3.5 w-3.5" />
          {running ? "Running 150-Question Audit..." : "Re-run Evaluation (150 Questions)"}
        </button>
      </div>

      {loading ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <div
              key={i}
              className="h-28 animate-pulse rounded-2xl border border-[#D59CC5]/60 bg-[#FCF8F8]"
            />
          ))}
        </div>
      ) : !report ? (
        <div className="rounded-3xl border border-[#D59CC5] bg-[#FCF8F8] p-8 text-center">
          <p className="text-sm font-semibold text-[#4D3A4D]">
            Evaluation results are not loaded yet. Click &ldquo;Re-run Evaluation&rdquo; to execute `evaluate.py`.
          </p>
        </div>
      ) : (
        <div className="space-y-8">
          {/* Top 6 KPI Cards */}
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {metrics.map((m) => {
              const Icon = m.icon;
              return (
                <div
                  key={m.label}
                  className="rounded-2xl border border-[#D59CC5] bg-[#FCF8F8] p-5 shadow-card transition hover:border-[#BE5CA9]"
                >
                  <div className="flex items-start justify-between">
                    <div>
                      <p className="text-xs font-bold uppercase tracking-wider text-[#4D3A4D]/65">
                        {m.label}
                      </p>
                      <p className="mt-2 font-display text-3xl font-bold text-[#4D3A4D]">
                        {m.value}
                      </p>
                      <p className="mt-1 text-xs text-[#4D3A4D]/75">{m.sub}</p>
                    </div>
                    <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#EADADA] text-[#BE5CA9]">
                      <Icon className="h-5 w-5" />
                    </div>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Category Breakdown + System Info */}
          <div className="grid gap-6 lg:grid-cols-12">
            <div className="rounded-3xl border border-[#D59CC5] bg-[#FCF8F8] p-6 shadow-card lg:col-span-7">
              <h3 className="font-display text-lg font-bold text-[#4D3A4D]">
                Suite Breakdown by Question Type
              </h3>
              <div className="mt-4 space-y-4">
                {report.category_breakdown.map((cb) => {
                  const passPct = Math.round((cb.passed / Math.max(1, cb.total)) * 100);
                  return (
                    <div key={cb.category} className="space-y-1.5">
                      <div className="flex items-center justify-between text-xs font-semibold text-[#4D3A4D]">
                        <span className="capitalize">
                          {cb.category.replace("_", " ")} ({cb.passed}/{cb.total} passed)
                        </span>
                        <span className="text-[#BE5CA9]">
                          {passPct}% · {cb.avg_latency_ms} ms
                        </span>
                      </div>
                      <div className="h-2.5 w-full overflow-hidden rounded-full bg-[#EADADA]">
                        <div
                          className="h-full rounded-full transition-all duration-500"
                          style={{
                            width: `${passPct}%`,
                            background: "linear-gradient(90deg, #4D3A4D 0%, #BE5CA9 100%)",
                          }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="flex flex-col justify-between rounded-3xl border border-[#D59CC5] bg-[#4D3A4D] p-6 text-[#EADADA] shadow-sunset lg:col-span-5">
              <div>
                <h3 className="font-display text-lg font-bold text-white">
                  Active Pipeline Configuration
                </h3>
                <p className="mt-1 text-xs text-[#D59CC5]">
                  Plug in custom models or datasets via environment variables.
                </p>

                <dl className="mt-5 space-y-3 text-xs">
                  <div className="rounded-xl bg-[#3A2B3A] p-3">
                    <dt className="text-[#D59CC5]">Retrieval Engine</dt>
                    <dd className="mt-0.5 font-semibold text-white">
                      FAISS IndexFlatIP + {report.retrieval_backend}
                    </dd>
                  </div>
                  <div className="rounded-xl bg-[#3A2B3A] p-3">
                    <dt className="text-[#D59CC5]">Instruct / Synthesizer</dt>
                    <dd className="mt-0.5 font-semibold text-white">
                      {report.llm_backend}
                    </dd>
                  </div>
                  <div className="rounded-xl bg-[#3A2B3A] p-3">
                    <dt className="text-[#D59CC5]">Last Evaluated</dt>
                    <dd className="mt-0.5 font-mono text-[11px] text-[#EADADA]">
                      {new Date(report.evaluated_at).toLocaleString()}
                    </dd>
                  </div>
                </dl>
              </div>
            </div>
          </div>

          {/* Sample Audited Cases */}
          <div className="rounded-3xl border border-[#D59CC5] bg-[#FCF8F8] p-6 shadow-card">
            <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
              <h3 className="font-display text-lg font-bold text-[#4D3A4D]">
                Audited Test Cases Sample
              </h3>
              <select
                value={filterCat}
                onChange={(e) => setFilterCat(e.target.value)}
                className="rounded-xl border border-[#D59CC5] bg-white px-3 py-1.5 text-xs font-semibold text-[#4D3A4D] focus:outline-none"
              >
                <option value="All">All Categories</option>
                {report.category_breakdown.map((cb) => (
                  <option key={cb.category} value={cb.category}>
                    {cb.category.replace("_", " ")}
                  </option>
                ))}
              </select>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-[#D59CC5]/50 text-[#4D3A4D]/70">
                    <th className="py-2.5 pr-3">ID</th>
                    <th className="py-2.5 pr-3">Suite</th>
                    <th className="py-2.5 pr-3">Query</th>
                    <th className="py-2.5 pr-3">Intent</th>
                    <th className="py-2.5 pr-3">Citations</th>
                    <th className="py-2.5 pr-3">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#D59CC5]/30">
                  {sampleCases.slice(0, 12).map((c) => (
                    <tr key={c.id} className="hover:bg-[#EADADA]/35">
                      <td className="py-2.5 pr-3 font-mono font-bold text-[#4D3A4D]">
                        {c.id}
                      </td>
                      <td className="py-2.5 pr-3 capitalize text-[#BE5CA9]">
                        {c.category.replace("_", " ")}
                      </td>
                      <td className="max-w-xs py-2.5 pr-3 font-medium text-[#4D3A4D]">
                        {Array.isArray(c.query) ? c.query.join(" → ") : c.query}
                      </td>
                      <td className="py-2.5 pr-3 text-[#4D3A4D]/80">
                        {c.observed_intent.replace("_", " ")}
                      </td>
                      <td className="py-2.5 pr-3 font-mono text-[11px] text-[#4D3A4D]">
                        {c.citations.length > 0 ? c.citations.slice(0, 3).join(", ") : "—"}
                      </td>
                      <td className="py-2.5 pr-3">
                        <span
                          className={`inline-block rounded-full px-2.5 py-0.5 text-[10px] font-bold ${
                            c.passed
                              ? "bg-[#BE5CA9] text-white"
                              : "bg-[#4D3A4D] text-[#EADADA]"
                          }`}
                        >
                          {c.passed ? "PASS" : "CHECK"}
                        </span>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
