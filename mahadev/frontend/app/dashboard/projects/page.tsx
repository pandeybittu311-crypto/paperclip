"use client";

import { useEffect, useState } from "react";
import { api, inr, shortDate } from "@/lib/api";
import { Badge, Empty, ErrorNote, Panel } from "@/components/ui";

type Project = {
  id: string; name: string; client_org_id: string; package_code: string;
  status: string; price_inr: number; progress: number; started_at: string; delivered_at: string | null;
};

const STEPS = ["Discover", "Audit", "Automation map", "Proposal", "Services", "Develop", "Test", "Deploy", "Train", "Maintain"];

export default function Projects() {
  const [items, setItems] = useState<Project[]>([]);
  const [err, setErr] = useState<string | null>(null);
  const [form, setForm] = useState({ client_org_id: "", name: "", package_code: "starter", price_inr: 2999 });

  async function load() {
    try { setItems(await api<Project[]>("/api/projects")); } catch (e: unknown) { setErr((e as Error).message); }
  }
  useEffect(() => { load(); }, []);

  async function create(e: React.FormEvent) {
    e.preventDefault(); setErr(null);
    try {
      await api("/api/projects", { method: "POST", body: JSON.stringify({ ...form, price_inr: Number(form.price_inr) }) });
      setForm({ client_org_id: "", name: "", package_code: "starter", price_inr: 2999 });
      load();
    } catch (e: unknown) { setErr((e as Error).message); }
  }

  async function advance(p: Project) {
    const order = ["planning", "in_progress", "review", "delivered", "maintenance"];
    const next = order[Math.min(order.indexOf(p.status) + 1, order.length - 1)];
    const progress = Math.min(100, p.progress + (next === "delivered" ? 100 - p.progress : 20));
    await api(`/api/projects/${p.id}/status?new_status=${next}&progress=${progress}`, { method: "PATCH" });
    load();
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Client Projects</h1>
        <p className="text-sm text-slate-400">10-step delivery pipeline, from discovery to monthly optimization.</p>
      </div>

      <Panel title="New project">
        <form onSubmit={create} className="grid gap-3 sm:grid-cols-5">
          <input className="input sm:col-span-2" placeholder="Client org id (from signup) *" value={form.client_org_id}
            onChange={(e) => setForm({ ...form, client_org_id: e.target.value })} required />
          <input className="input sm:col-span-2" placeholder="Project name *" value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })} required />
          <select className="input" value={form.package_code} onChange={(e) => setForm({ ...form, package_code: e.target.value })}>
            {["starter", "automation", "transformation", "custom-agent", "maintenance"].map((p) => <option key={p}>{p}</option>)}
          </select>
          <input className="input" type="number" placeholder="Price ₹" value={form.price_inr}
            onChange={(e) => setForm({ ...form, price_inr: Number(e.target.value) })} />
          <button className="btn-primary sm:col-span-4">Create project</button>
        </form>
        <ErrorNote message={err} />
      </Panel>

      <div className="space-y-4">
        {items.length === 0 && <Empty>No projects yet.</Empty>}
        {items.map((p) => (
          <Panel key={p.id} title={p.name}
            action={<div className="flex items-center gap-2">
              <Badge tone={p.status}>{p.status.replace("_", " ")}</Badge>
              <button className="btn-ghost px-3 py-1 text-xs" onClick={() => advance(p)}>advance →</button>
            </div>}>
            <div className="flex flex-wrap items-center gap-x-6 gap-y-1 text-xs text-slate-400">
              <span>Package: <b className="text-slate-200">{p.package_code}</b></span>
              <span>Value: <b className="text-teal-soft">{inr(p.price_inr)}</b></span>
              <span>Started: {shortDate(p.started_at)}</span>
              <span>{p.delivered_at ? `Delivered: ${shortDate(p.delivered_at)}` : ""}</span>
            </div>
            <div className="mt-3 flex items-center gap-3">
              <div className="h-2 flex-1 rounded-full bg-white/5">
                <div className="h-2 rounded-full bg-gradient-to-r from-teal-glow to-grape-500" style={{ width: `${p.progress}%` }} />
              </div>
              <span className="text-xs font-bold text-slate-200">{p.progress}%</span>
            </div>
            <div className="mt-3 flex flex-wrap gap-1">
              {STEPS.map((s, i) => {
                const reached = p.progress >= Math.round(((i + 1) / STEPS.length) * 100) - 10;
                return <span key={s} className={`rounded-md px-2 py-0.5 text-[10px] ${reached ? "bg-teal-glow/15 text-teal-soft" : "bg-white/5 text-slate-500"}`}>{i + 1}. {s}</span>;
              })}
            </div>
          </Panel>
        ))}
      </div>
    </div>
  );
}
