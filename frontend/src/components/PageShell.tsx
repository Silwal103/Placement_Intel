import type { ReactNode } from "react";

export default function PageShell({
  title,
  description,
  children,
}: {
  title: string;
  description: string;
  children: ReactNode;
}) {
  return (
    <main className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 py-10">
      <div className="max-w-4xl mx-auto px-6">
        <section className="mb-10">
          <div className="bg-slate-900/80 border border-slate-800 rounded-[2rem] p-8 shadow-[0_35px_60px_-30px_rgba(15,23,42,0.85)] backdrop-blur-xl">
            <div className="space-y-3">
              <h1 className="text-3xl sm:text-4xl font-semibold text-white tracking-tight">
                {title}
              </h1>
              <p className="text-slate-400 leading-7 text-sm sm:text-base">
                {description}
              </p>
            </div>
          </div>
        </section>
        {children}
      </div>
    </main>
  );
}
