"use client";

import { useEffect, useState } from "react";
import { api, inr } from "@/lib/api";
import { Badge, Empty, ErrorNote, Panel } from "@/components/ui";

type Lead = {
  id: string; business_name: string; contact_name: string; phone: string; city: string;
  industry: string; source: string; status: string; score: number;
  expected_value_inr: number; notes: string;
};

const STATUSES = ["new", "contacted", "qualified", "proposal", "won", "lost"];

export default function Leads() {
  const [leads, setLeads] = useState<Lead[]>([]);
  const [err, setErr] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [form, setForm] = useState({ business_name: "", industry: "", city: "", phone: "", notes: "", source: "walk-in" });
  const [lastAi, setLastAi] = useState<string | null>(null);

  async function load() {
    try { setLeads(await api<Lead[]>("/api/leads")); } catch (e: unknown) { setErr((e as Error).message); }
  }
  useEffect(() => { load(); }, []);

  async function addLead(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true); setErr(null);
    try {
      const res = await api<{ id: string; score: number; ai: { tier: string; suggested_next_step: string } }>(
        "/api/leads", { method: "POST", body: JSON.stringify({ ...form, business_name: form.business_name || "Untitled" }) });
      setLastAi(`AI scored this lead ${res.score}/100 (${res.ai.tier}) → ${res.ai.suggested_next_step}`);
      setForm({ business_name: "", industry: "", city: "", phone: "", notes: "", source: "walk-in" });
      await load();
    } catch (e: unknown) { setErr((e as Error).message); } finally { setBusy(false); }
  }

  async function setStatus(id: string, status: string) {
    await api(`/api/leads/${id}/status?new_status=${status}`, { method: "PATCH" });
    load();
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Leads &amp; Sales Pipeline</h1>
        <p className="text-sm text-slate-400">Every lead is auto-scored by the AI Sales Department on creation.</p>
      </div>

      <Panel title="Add lead (AI scores instantly)">
        <form onSubmit={addLead} className="grid gap-3 sm:grid-cols-3">
          <input className="input" placeholder="Business name *" value={form.business_name}
            onChange={(e) => setForm({ ...form, business_name: e.target.value })} required />
          <input className="input" placeholder="Industry (clinic, cafe, school…)" value={form.industry}
            onChange={(e) => setForm({ ...form, industry: e.target.value })} />
          <input className="input" placeholder="City" value={form.city}
            onChange={(e) => setForm({ ...form, city: e.target.value })} />
          <input className="input" placeholder="Phone" value={form.phone}
            onChange={(e) => setForm({ ...form, phone: e.target.value })} />
          <select className="input" value={form.source} onChange={(e) => setForm({ ...form, source: e.target.value })}>
            {["walk-in", "whatsapp", "maps", "instagram", "referral", "manual"].map((s) =>
              <option key={s} value={s}>{s}</option>)}
          </select>
          <input className="input sm:col-span-2" placeholder="Notes — what do they need?" value={form.notes}
            onChange={(e) => setForm({ ...form, notes: e.target.value })} />
          <button className="btn-primary" disabled={busy}>{busy ? "Scoring…" : "Add & Score"}</button>
        </form>
        {lastAi && <p className="mt-3 rounded-xl border border-teal-glow/30 bg-teal-glow/10 px-3 py-2 text-sm text-teal-soft">🤖 {lastAi}</p>}
        <ErrorNote message={err} />
      </Panel>

      <Panel title={`Pipeline (${leads.length})`}>
        {leads.length === 0 ? <Empty>No leads yet.</Empty> : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[720px]">
              <thead><tr className="border-b border-white/10">
                <th className="th">Business</th><th className="th">Industry</th><th className="th">Source</th>
                <th className="th">Score</th><th className="th">Value</th><th className="th">Status</th>
              </tr></thead>
              <tbody>
                {leads.map((l) => (
                  <tr key={l.id} className="border-b border-white/5 last:border-0">
                    <td className="td">
                      <p className="font-semibold text-white">{l.business_name}</p>
                      <p className="text-xs text-slate-500">{l.contact_name} {l.phone && `· ${l.phone}`} {l.city && `· ${l.city}`}</p>
                    </td>
                    <td className="td text-slate-300">{l.industry || "—"}</td>
                    <td className="td text-slate-400">{l.source}</td>
                    <td className="td">
                      <Badge tone={l.score >= 75 ? "hot" : l.score >= 55 ? "warm" : "cold"}>{l.score}</Badge>
                    </td>
                    <td className="td">{l.expected_value_inr ? inr(l.expected_value_inr) : "—"}</td>
                    <td className="td">
                      <select className="input py-1 text-xs" value={l.status}
                        onChange={(e) => setStatus(l.id, e.target.value)}>
                        {STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
                      </select>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Panel>
    </div>
  );
}
