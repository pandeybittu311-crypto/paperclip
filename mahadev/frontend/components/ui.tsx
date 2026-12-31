"use client";

import { ReactNode } from "react";

export function StatCard({ label, value, sub, accent = "teal" }: {
  label: string; value: string; sub?: string; accent?: "teal" | "purple" | "amber";
}) {
  const ring = accent === "teal" ? "from-teal-glow/20" : accent === "purple" ? "from-grape-500/20" : "from-amber-500/20";
  return (
    <div className={`panel relative overflow-hidden p-5`}>
      <div className={`absolute inset-x-0 top-0 h-px bg-gradient-to-r ${ring} to-transparent`} />
      <p className="text-xs font-medium uppercase tracking-wider text-slate-400">{label}</p>
      <p className="mt-2 text-2xl font-bold text-white">{value}</p>
      {sub && <p className="mt-1 text-xs text-slate-400">{sub}</p>}
    </div>
  );
}

const TONES: Record<string, string> = {
  new: "bg-sky-500/15 text-sky-300 border-sky-500/30",
  contacted: "bg-indigo-500/15 text-indigo-300 border-indigo-500/30",
  qualified: "bg-teal-500/15 text-teal-300 border-teal-500/30",
  proposal: "bg-grape-500/15 text-grape-300 border-grape-500/30",
  won: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  lost: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  hot: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  warm: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  cold: "bg-slate-500/15 text-slate-300 border-slate-500/30",
  pending: "bg-amber-500/15 text-amber-300 border-amber-500/30",
  approved: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  rejected: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  todo: "bg-slate-500/15 text-slate-300 border-slate-500/30",
  doing: "bg-sky-500/15 text-sky-300 border-sky-500/30",
  blocked: "bg-rose-500/15 text-rose-300 border-rose-500/30",
  done: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  planning: "bg-slate-500/15 text-slate-300 border-slate-500/30",
  in_progress: "bg-sky-500/15 text-sky-300 border-sky-500/30",
  review: "bg-grape-500/15 text-grape-300 border-grape-500/30",
  delivered: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  maintenance: "bg-teal-500/15 text-teal-300 border-teal-500/30",
  draft: "bg-slate-500/15 text-slate-300 border-slate-500/30",
  sent: "bg-sky-500/15 text-sky-300 border-sky-500/30",
  paid: "bg-emerald-500/15 text-emerald-300 border-emerald-500/30",
  overdue: "bg-rose-500/15 text-rose-300 border-rose-500/30",
};

export function Badge({ tone, children }: { tone: string; children: ReactNode }) {
  const cls = TONES[tone] ?? "bg-white/10 text-slate-300 border-white/20";
  return (
    <span className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium ${cls}`}>
      {children}
    </span>
  );
}

export function Panel({ title, action, children, className = "" }: {
  title?: string; action?: ReactNode; children: ReactNode; className?: string;
}) {
  return (
    <section className={`panel p-5 ${className}`}>
      {(title || action) && (
        <header className="mb-4 flex items-center justify-between">
          {title && <h2 className="text-sm font-semibold uppercase tracking-wider text-slate-300">{title}</h2>}
          {action}
        </header>
      )}
      {children}
    </section>
  );
}

export function Bar({ value, max, label, color = "bg-teal-glow" }: {
  value: number; max: number; label: string; color?: string;
}) {
  const pct = max > 0 ? Math.round((value / max) * 100) : 0;
  return (
    <div className="flex items-center gap-3">
      <span className="w-28 shrink-0 truncate text-xs text-slate-400">{label}</span>
      <div className="h-2.5 flex-1 rounded-full bg-white/5">
        <div className={`h-2.5 rounded-full ${color}`} style={{ width: `${pct}%` }} />
      </div>
      <span className="w-8 text-right text-xs font-semibold text-slate-200">{value}</span>
    </div>
  );
}

export function Empty({ children }: { children: ReactNode }) {
  return <p className="py-8 text-center text-sm text-slate-500">{children}</p>;
}

export function ErrorNote({ message }: { message: string | null }) {
  if (!message) return null;
  return <p className="rounded-xl border border-rose-500/30 bg-rose-500/10 px-3 py-2 text-sm text-rose-300">{message}</p>;
}
