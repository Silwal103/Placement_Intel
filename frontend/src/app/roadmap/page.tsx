"use client";
import { COMPANIES } from "@/lib/constants";
import { useState } from "react";
import { Map, Loader2, CheckCircle } from "lucide-react";
import { queryPlacementData } from "@/lib/api";
import ReactMarkdown from "react-markdown";
import PageShell from "@/components/PageShell";

const WEEKS = ["2 weeks", "4 weeks", "8 weeks"];

export default function RoadmapPage() {
  const [company, setCompany] = useState("");
  const [timeframe, setTimeframe] = useState("4 weeks");
  const [roadmap, setRoadmap] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  async function handleGenerate() {
    if (!company) return;
    setLoading(true);
    setRoadmap(null);

    const question = `Create a ${timeframe} preparation roadmap for a VESIT IT student targeting ${company} placements. 
    Include: specific topics to study, resources seniors recommended, round-wise preparation strategy, and daily/weekly goals. 
    Base this on what seniors actually faced in ${company} interviews.`;

    try {
      const data = await queryPlacementData({ question, company });
      setRoadmap(data.answer);
    } catch {
      setRoadmap("Failed to generate roadmap. Make sure both services are running.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <PageShell
      title="Prep Roadmap"
      description="Build a company-specific study plan from senior placements, interview rounds, and topic recommendations."
    >
      <div className="space-y-8">
        <div className="rounded-3xl border border-slate-800 bg-slate-900/70 p-7 shadow-2xl shadow-slate-950/40 backdrop-blur-xl">
          <div className="mb-3">
            <h2 className="text-xl font-semibold text-white">Prep Roadmap</h2>
            <p className="text-slate-400 text-sm">Personalized study plan based on what seniors actually faced</p>
          </div>
          <div className="grid gap-4 sm:grid-cols-[1.4fr_1fr_1fr]">
        <select
          value={company}
          onChange={e => setCompany(e.target.value)}
          className="w-full rounded-2xl border border-slate-800 bg-slate-950/80 px-4 py-3 text-sm text-slate-100 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition"
        >
          <option value="">Target company</option>
          {COMPANIES.map(c => <option key={c} value={c}>{c}</option>)}
        </select>

        <select
          value={timeframe}
          onChange={e => setTimeframe(e.target.value)}
          className="w-full rounded-2xl border border-slate-800 bg-slate-950/80 px-4 py-3 text-sm text-slate-100 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition"
        >
          {WEEKS.map(w => <option key={w} value={w}>{w}</option>)}
        </select>

        <button
          onClick={handleGenerate}
          disabled={!company || loading}
          className="inline-flex h-full min-h-[56px] items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-blue-600 to-violet-600 px-6 py-3 text-sm font-semibold text-white transition hover:-translate-y-0.5 disabled:bg-slate-700 disabled:cursor-not-allowed"
        >
          {loading ? <Loader2 size={16} className="animate-spin" /> : <Map size={16} />}
          Generate
        </button>
      </div>
    </div>

      {roadmap && (
        <div className="rounded-3xl border border-slate-800 bg-slate-950/80 p-7 shadow-2xl shadow-slate-950/40 backdrop-blur-xl">
          <div className="mb-4 flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div className="flex items-center gap-3">
              <div className="grid h-11 w-11 place-items-center rounded-2xl bg-emerald-600 text-white shadow-lg shadow-emerald-500/20">
                <CheckCircle size={18} />
              </div>
              <div>
                <p className="text-sm uppercase tracking-[0.24em] text-slate-400">Roadmap</p>
                <h3 className="text-xl font-semibold text-white">{timeframe} roadmap for {company}</h3>
              </div>
            </div>
          </div>
          <div className="prose prose-invert prose-sm max-w-none text-slate-200">
            <ReactMarkdown>{roadmap}</ReactMarkdown>
          </div>
        </div>
      )}

      {!roadmap && !loading && company && (
        <div className="rounded-3xl border border-slate-800 bg-slate-950/80 p-10 text-center text-slate-500">
          Click Generate to build your roadmap
        </div>
      )}

      {!company && (
        <div className="rounded-3xl border border-slate-800 bg-slate-950/80 p-10 text-center text-slate-500">
          Select a target company to get started
        </div>
      )}
      </div>
    </PageShell>
  );
}