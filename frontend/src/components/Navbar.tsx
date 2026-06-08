"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { BookOpen, Building2, Map } from "lucide-react";

const links = [
  { href: "/",        label: "Query Interface",     icon: BookOpen  },
  { href: "/company", label: "Company Intelligence", icon: Building2 },
  { href: "/roadmap", label: "Prep Roadmap",         icon: Map       },
];

export default function Navbar() {
  const pathname = usePathname();

  return (
    <div className="sticky top-0 z-50 border-b border-slate-800 bg-slate-950/95 backdrop-blur-xl">
      <div className="max-w-4xl mx-auto px-6 py-4">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-3">
            <div className="grid h-11 w-11 place-items-center rounded-2xl bg-gradient-to-br from-blue-600 to-violet-600 shadow-lg shadow-slate-950/30">
              <BookOpen className="text-white" size={22} />
            </div>
            <div>
              <h1 className="text-lg font-semibold text-white">VESIT Placement Intel</h1>
              <p className="text-xs text-slate-400">IT Department · Powered by senior experiences</p>
            </div>
          </div>
          <div className="flex flex-wrap gap-2">
            {links.map(({ href, label, icon: Icon }) => {
              const className = pathname === href
                ? "inline-flex items-center gap-2 rounded-full border border-blue-500 bg-blue-600 px-4 py-2 text-sm font-medium text-white transition"
                : "inline-flex items-center gap-2 rounded-full border border-slate-800 bg-slate-950 px-4 py-2 text-sm font-medium text-slate-300 transition hover:border-slate-700 hover:bg-slate-900 hover:text-white";
              return (
                <Link key={href} href={href} className={className}>
                  <Icon size={14} />
                  {label}
                </Link>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
}