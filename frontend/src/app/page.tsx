"use client";
import { COMPANIES } from "@/lib/constants";
import { useState } from "react";
import { Search, Loader2, BookOpen, Building2, Clock } from "lucide-react";
import ReactMarkdown from "react-markdown";
import { queryPlacementData } from "@/lib/api";
import type { QueryResponse } from "@/types";
import PageShell from "@/components/PageShell";

export default function Home() {
  const [question, setQuestion] = useState("");
  const [company, setCompany] = useState("");
  const [result, setResult] = useState<QueryResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!question.trim()) return;

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await queryPlacementData({
        question,
        company: company || undefined,
      });
      setResult(data);
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <PageShell
      title="Placement Intelligence"
      description="Search VESIT placement insights across companies, rounds, packages, and senior advice."
    >
      <div className="space-y-8">
        {/* Query Form */}
        <div className="bg-slate-900/70 border border-slate-800 rounded-3xl p-7 shadow-2xl shadow-slate-950/40 backdrop-blur-xl">
          <h2 className="text-xl font-semibold mb-4 text-white">Ask about placement experiences</h2>
          <form onSubmit={handleSubmit} className="space-y-5">
            <div>
              <label className="text-sm text-gray-300 mb-2 block font-medium">Your question</label>
              <div className="relative">
                <Search className="absolute left-3 top-3.5 text-gray-400" size={18} />
                <input
                  type="text"
                  value={question}
                  onChange={e => setQuestion(e.target.value)}
                  placeholder="e.g. What technical topics does TCS ask about?"
                  className="w-full rounded-2xl border border-slate-800 bg-slate-950/80 px-4 py-3 pl-11 text-sm text-slate-100 placeholder-slate-500 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition"
                />
              </div>
            </div>

            <div className="flex gap-3">
              <div className="flex-1">
                <label className="text-sm text-gray-300 mb-2 block font-medium">Filter by company (optional)</label>
                <select
                  value={company}
                  onChange={e => setCompany(e.target.value)}
                  className="w-full rounded-2xl border border-slate-800 bg-slate-950/80 px-4 py-3 text-sm text-slate-100 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition"
                >
                  <option value="">All companies</option>
                  {COMPANIES.map(c => (
                    <option key={c} value={c}>{c}</option>
                  ))}
                </select>
              </div>

              <div className="flex items-end">
                <button
                  type="submit"
                  disabled={loading || !question.trim()}
                  className="inline-flex items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-blue-600 to-violet-600 px-6 py-3 text-sm font-semibold text-white shadow-lg shadow-blue-500/20 transition hover:-translate-y-0.5 disabled:bg-slate-700 disabled:cursor-not-allowed"
                >
                  {loading ? (
                    <><Loader2 size={16} className="animate-spin" /> Searching...</>
                  ) : (
                    <><Search size={16} /> Search</>
                  )}
                </button>
              </div>
            </div>
          </form>
        </div>

        {/* Error */}
        {error && (
          <div className="mt-6 rounded-3xl border border-red-700 bg-red-950/80 p-5 text-red-200 shadow-inner">
            {error}
          </div>
        )}

        {/* Result */}
        {result && (
          <div className="space-y-6">
            <div className="bg-slate-900/70 border border-slate-800 rounded-3xl p-7 shadow-2xl shadow-slate-950/40 backdrop-blur-xl">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-semibold text-gray-200 flex items-center gap-2">
                  <div className="w-6 h-6 bg-green-600 rounded-full flex items-center justify-center">
                    <BookOpen size={14} className="text-white" />
                  </div>
                  Detailed Answer
                </h2>
                <div className="flex items-center gap-1 text-xs text-gray-400 bg-gray-800 px-2 py-1 rounded-full">
                  <Clock size={12} />
                  {(result.responseTimeMs / 1000).toFixed(1)}s response time
                </div>
              </div>
              <div className="text-sm leading-relaxed prose prose-invert prose-sm max-w-none prose-headings:text-gray-200 prose-p:text-gray-300 prose-strong:text-white prose-code:text-blue-400 prose-code:bg-gray-800 prose-code:px-1 prose-code:py-0.5 prose-code:rounded">
                <ReactMarkdown>{result.answer}</ReactMarkdown>
              </div>
            </div>

            {/* Sources */}
            <div className="bg-slate-900/70 border border-slate-800 rounded-3xl p-7 shadow-2xl shadow-slate-950/40 backdrop-blur-xl">
              <div className="mb-4 flex items-center gap-3">
                <div className="grid h-11 w-11 place-items-center rounded-2xl bg-blue-600 text-white shadow-lg shadow-blue-500/20">
                  <Building2 size={18} />
                </div>
                <div>
                  <p className="text-sm uppercase tracking-[0.24em] text-slate-400">Sources</p>
                  <h2 className="text-xl font-semibold text-white">Placement experiences ({result.sources.length})</h2>
                </div>
              </div>
              <div className="grid gap-4">
                {result.sources.map((source, i) => (
                  <div
                    key={i}
                    className="rounded-3xl border border-slate-800 bg-slate-950/80 p-5 transition hover:border-blue-500/50 hover:shadow-lg"
                  >
                    <div className="flex items-start justify-between gap-4">
                      <div className="flex items-start gap-3">
                        <div className="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center shrink-0 mt-0.5">
                          <Building2 size={16} className="text-white" />
                        </div>
                        <div>
                          <p className="text-sm font-semibold text-gray-200">
                            {source.student} · {source.company}
                          </p>
                          <p className="text-xs text-gray-400 mt-1">
                            {source.section} · {source.year}
                            {source.package && ` · ₹${source.package} LPA`}
                          </p>
                        </div>
                      </div>
                      <div className="text-right">
                        <span className={`text-xs px-2 py-1 rounded-full font-medium ${
                          source.score > 0.8 ? 'bg-green-600/20 text-green-400' :
                          source.score > 0.6 ? 'bg-yellow-600/20 text-yellow-400' :
                          'bg-red-600/20 text-red-400'
                        }`}>
                          {(source.score * 100).toFixed(0)}% relevance
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </PageShell>
  );
}