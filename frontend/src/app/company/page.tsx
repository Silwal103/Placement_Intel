"use client";
import { COMPANIES } from "@/lib/constants";
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import { Building2, Loader2, TrendingUp, Users, DollarSign, BookOpen } from "lucide-react";
import { queryPlacementData } from "@/lib/api";
import PageShell from "@/components/PageShell";

const ASPECTS = [
  { key: "rounds",    label: "Interview Rounds",   icon: Users,      question: (c: string) => `How many rounds does ${c} have and what happens in each round?` },
  { key: "technical", label: "Technical Topics",   icon: BookOpen,   question: (c: string) => `What technical topics and questions does ${c} ask in interviews?` },
  { key: "package",   label: "Package & Role",     icon: DollarSign, question: (c: string) => `What package and job role does ${c} offer to VESIT IT students?` },
  { key: "tips",      label: "Senior Tips",        icon: TrendingUp, question: (c: string) => `What tips do seniors give for cracking ${c} placement?` },
];

export default function CompanyPage() {
  const [company, setCompany] = useState("");
  const [results, setResults] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState<string | null>(null);
  const [fetched, setFetched] = useState(false);

  async function fetchAspect(key: string, question: string, label: string) {
    setLoading(key);
    try {
      const data = await queryPlacementData({ question, company, aspect: label });
      setResults(prev => ({ ...prev, [key]: data.answer }));
    } catch {
      setResults(prev => ({ ...prev, [key]: "Failed to fetch. Try again." }));
    } finally {
      setLoading(null);
    }
  }

  async function handleCompanySelect(selected: string) {
    setCompany(selected);
    setResults({});
    setFetched(false);
  }

  async function handleFetchAll() {
    if (!company) return;
    setFetched(true);
    setResults({});
    for (const aspect of ASPECTS) {
      await fetchAspect(aspect.key, aspect.question(company), aspect.label);
    }
  }

  return (
    <PageShell
      title="Company Intelligence"
      description="Explore company-specific placement patterns, interview structure, and senior tips in a unified layout."
    >
      <div className="space-y-8">
        <div className="rounded-3xl border border-slate-800 bg-slate-900/70 p-7 shadow-2xl shadow-slate-950/40 backdrop-blur-xl">
          <div className="mb-3">
            <h2 className="text-xl font-semibold text-white">Company Intelligence</h2>
            <p className="text-slate-400 text-sm">Deep dive into any company's placement pattern</p>
          </div>
          <div className="grid gap-4 sm:grid-cols-[1.7fr_0.9fr]">
            <select
              value={company}
              onChange={e => handleCompanySelect(e.target.value)}
              className="w-full rounded-2xl border border-slate-800 bg-slate-950/80 px-4 py-3 text-sm text-slate-100 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20 transition"
            >
              <option value="">Select a company</option>
              {COMPANIES.map(c => <option key={c} value={c}>{c}</option>)}
            </select>
            <button
              onClick={handleFetchAll}
              disabled={!company || loading !== null}
              className="inline-flex h-full min-h-[56px] items-center justify-center gap-2 rounded-2xl bg-gradient-to-r from-blue-600 to-violet-600 px-6 py-3 text-sm font-semibold text-white transition hover:-translate-y-0.5 disabled:bg-slate-700 disabled:cursor-not-allowed"
            >
              {loading ? <Loader2 size={16} className="animate-spin" /> : <Building2 size={16} />}
              Analyze
            </button>
          </div>
        </div>

        {fetched && (
        <div className="grid gap-4">
          {ASPECTS.map(({ key, label, icon: Icon }) => (
            <div key={key} className="rounded-3xl border border-slate-800 bg-slate-950/80 p-6 shadow-lg shadow-slate-950/10 transition hover:border-blue-500/50">
              <div className="flex items-start gap-3 mb-4">
                <div className="grid h-10 w-10 place-items-center rounded-2xl bg-blue-600 text-white shadow-lg shadow-blue-500/20">
                  <Icon size={16} />
                </div>
                <div className="flex-1">
                  <h3 className="text-base font-semibold text-white">{label}</h3>
                  <p className="text-sm text-slate-400">{company}</p>
                </div>
                {loading === key && <Loader2 size={14} className="animate-spin text-slate-400" />}
              </div>
              {results[key] ? (
                <div className="prose prose-invert prose-sm max-w-none text-slate-200">
                  <ReactMarkdown>{results[key]}</ReactMarkdown>
                </div>
              ) : (
                <p className="text-sm text-slate-500">{fetched ? "No data available yet." : "Choose a company and click Analyze."}</p>
              )}
            </div>
          ))}
        </div>
      )}

      {!fetched && company && (
        <div className="text-center py-16 text-gray-500 text-sm">
          Click Analyze to load {company}'s placement intelligence
        </div>
      )}

      {!company && (
        <div className="text-center py-16 text-gray-500 text-sm">
          Select a company to get started
        </div>
      )}
      </div>
    </PageShell>
  );
}