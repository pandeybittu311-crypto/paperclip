"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api, inr } from "@/lib/api";
import { Badge, Bar, Empty, ErrorNote, Panel, StatCard } from "@/components/ui";
import { Donut, Sparkline } from "@/components/charts";

type Dash = {
  revenue_this_month_inr: number;
  pipeline_value_inr: number;
  active_clients: number;
  leads_by_status: Record<string, number>;
  projects_by_status: Record<string, number>;
  agent_runs_today: number;
  pending_approvals: number;
  mrr_inr: number;
  recent_invoices: { number: string; amount_inr: number; status: string; issued_at: string }[];
};

const LEAD_COLORS: Record<string, string> = {
  new: "#38BDF8", contacted: "#818CF8", qualified: "#14B8A6",
  proposal: "#8B5CF6", won: "#34D399", lost: "#F87171",
};

export default function Overview() {
  const [d, setD] = useState<Dash | null>(null);
  const [err, setErr] = useState<string | null>(null);

  useEffect(() => {
    api<Dash>("/api/dashboard").then(setD).catch((e) => setErr(String(e.message || e)));
  }, []);

  if (err) return <ErrorNote message={err} />;
  if (!d) return <Empty>Loading agency overview…</Empty>;

  const leadMax = Math.max(1, ...Object.values(d.leads_by_status));
  const slices = Object.entries(d.leads_by_status).map(([k, v]) => ({
    label: k, value: v, color: LEAD_COLORS[k] ?? "#94A3B8",
  }));

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Agency Overview</h1>
        <p className="text-sm text-slate-400">Revenue, pipeline and AI workforce activity at a glance.</p>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard label="Revenue this month" value={inr(d.revenue_this_month_inr)} sub={`MRR ${inr(d.mrr_inr)}`} accent="teal" />
        <StatCard label="Pipeline value" value={inr(d.pipeline_value_inr)} sub={`${Object.values(d.leads_by_status).reduce((a, b) => a + b, 0)} open leads`} accent="purple" />
        <StatCard label="Active clients" value={String(d.active_clients)} sub="in delivery / maintenance" accent="amber" />
        <StatCard label="AI runs today" value={String(d.agent_runs_today)} sub={`${d.pending_approvals} approvals pending`} />
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <Panel title="Lead pipeline">
          {slices.length ? <Donut slices={slices} /> : <Empty>No leads yet — add your first prospect.</Empty>}
        </Panel>
        <Panel title="Pipeline by stage">
          <div className="space-y-3">
            {Object.entries(d.leads_by_status).length === 0 && <Empty>Pipeline is empty.</Empty>}
            {Object.entries(d.leads_by_status).map(([k, v]) => (
              <Bar key={k} label={k} value={v} max={leadMax}
                color={k === "won" ? "bg-emerald-400" : k === "lost" ? "bg-rose-400" : "bg-teal-glow"} />
            ))}
          </div>
          <div className="mt-5 border-t border-white/10 pt-4">
            <p className="mb-2 text-xs font-semibold uppercase tracking-wider text-slate-400">Run activity (7 samples)</p>
            <Sparkline points={[3, 6, 4, 9, 7, d.agent_runs_today + 2, d.agent_runs_today + 5]} />
          </div>
        </Panel>
      </div>

      <div className="grid gap-5 lg:grid-cols-2">
        <Panel title="Projects by status"
          action={<Link href="/dashboard/projects" className="text-xs text-teal-soft hover:underline">manage →</Link>}>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
            {Object.entries(d.projects_by_status).length === 0 && <Empty>No projects yet.</Empty>}
            {Object.entries(d.projects_by_status).map(([k, v]) => (
              <div key={k} className="rounded-xl border border-white/10 bg-white/5 p-3">
                <Badge tone={k}>{k.replace("_", " ")}</Badge>
                <p className="mt-2 text-xl font-bold text-white">{v}</p>
              </div>
            ))}
          </div>
        </Panel>
        <Panel title="Recent invoices"
          action={<Link href="/dashboard/invoices" className="text-xs text-teal-soft hover:underline">all invoices →</Link>}>
          {d.recent_invoices.length === 0 ? <Empty>No invoices yet.</Empty> : (
            <table className="w-full">
              <tbody>
                {d.recent_invoices.map((i) => (
                  <tr key={i.number} className="border-b border-white/5 last:border-0">
                    <td className="td font-mono text-xs">{i.number}</td>
                    <td className="td font-semibold">{inr(i.amount_inr)}</td>
                    <td className="td"><Badge tone={i.status}>{i.status}</Badge></td>
                    <td className="td text-right text-xs text-slate-400">{new Date(i.issued_at).toLocaleDateString("en-IN")}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </Panel>
      </div>
    </div>
  );
}
