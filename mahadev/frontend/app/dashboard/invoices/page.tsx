"use client";

import { useEffect, useState } from "react";
import { api, inr, shortDate } from "@/lib/api";
import { Badge, Empty, ErrorNote, Panel } from "@/components/ui";

type Invoice = {
  id: string; number: string; client_org_id: string; amount_inr: number;
  kind: string; status: string; issued_at: string; paid_at: string | null;
};

export default function Invoices() {
  const [items, setItems] = useState<Invoice[]>([]);
  const [err, setErr] = useState<string | null>(null);
  const [form, setForm] = useState({ client_org_id: "", amount_inr: 2999, kind: "one_time" });

  async function load() {
    try { setItems(await api<Invoice[]>("/api/invoices")); } catch (e: unknown) { setErr((e as Error).message); }
  }
  useEffect(() => { load(); }, []);

  async function create(e: React.FormEvent) {
    e.preventDefault(); setErr(null);
    try {
      await api("/api/invoices", { method: "POST", body: JSON.stringify({ ...form, amount_inr: Number(form.amount_inr) }) });
      setForm({ client_org_id: "", amount_inr: 2999, kind: "one_time" });
      load();
    } catch (e: unknown) { setErr((e as Error).message); }
  }

  async function markPaid(inv: Invoice) {
    await api(`/api/invoices/${inv.id}/mark-paid`, { method: "POST" });
    load();
  }

  const paid = items.filter((i) => i.status === "paid");
  const collected = paid.reduce((s, i) => s + i.amount_inr, 0);
  const outstanding = items.filter((i) => i.status !== "paid").reduce((s, i) => s + i.amount_inr, 0);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Revenue &amp; Invoices</h1>
        <p className="text-sm text-slate-400">Collected {inr(collected)} · Outstanding {inr(outstanding)}</p>
      </div>

      <Panel title="New invoice">
        <form onSubmit={create} className="grid gap-3 sm:grid-cols-4">
          <input className="input sm:col-span-2" placeholder="Client org id *" value={form.client_org_id}
            onChange={(e) => setForm({ ...form, client_org_id: e.target.value })} required />
          <input className="input" type="number" placeholder="Amount ₹" value={form.amount_inr}
            onChange={(e) => setForm({ ...form, amount_inr: Number(e.target.value) })} required />
          <select className="input" value={form.kind} onChange={(e) => setForm({ ...form, kind: e.target.value })}>
            <option value="one_time">one-time</option><option value="monthly">monthly</option>
          </select>
          <button className="btn-primary sm:col-span-4">Create draft invoice</button>
        </form>
        <ErrorNote message={err} />
      </Panel>

      <Panel title={`Invoices (${items.length})`}>
        {items.length === 0 ? <Empty>No invoices yet.</Empty> : (
          <div className="overflow-x-auto">
            <table className="w-full min-w-[640px]">
              <thead><tr className="border-b border-white/10">
                <th className="th">Number</th><th className="th">Amount</th><th className="th">Kind</th>
                <th className="th">Issued</th><th className="th">Status</th><th className="th"></th>
              </tr></thead>
              <tbody>
                {items.map((i) => (
                  <tr key={i.id} className="border-b border-white/5 last:border-0">
                    <td className="td font-mono text-xs">{i.number}</td>
                    <td className="td font-semibold">{inr(i.amount_inr)}</td>
                    <td className="td text-slate-400">{i.kind}</td>
                    <td className="td text-slate-400">{shortDate(i.issued_at)}</td>
                    <td className="td"><Badge tone={i.status}>{i.status}</Badge></td>
                    <td className="td text-right">
                      {i.status !== "paid" && (
                        <button className="btn-ghost px-3 py-1 text-xs" onClick={() => markPaid(i)}>mark paid</button>
                      )}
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
