"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { Badge, Empty, ErrorNote, Panel } from "@/components/ui";

type Approval = {
  id: string; action_type: string; summary: string; status: string;
  payload: Record<string, unknown>; decided_by: string | null; created_at: string;
};

export default function Approvals() {
  const [items, setItems] = useState<Approval[]>([]);
  const [filter, setFilter] = useState("pending");
  const [err, setErr] = useState<string | null>(null);

  async function load(f = filter) {
    try { setItems(await api<Approval[]>(`/api/approvals?status_filter=${f}`)); }
    catch (e: unknown) { setErr((e as Error).message); }
  }
  useEffect(() => { load(filter); }, [filter]); // eslint-disable-line react-hooks/exhaustive-deps

  async function decide(id: string, decision: "approved" | "rejected") {
    try {
      await api(`/api/approvals/${id}/decision`, { method: "POST", body: JSON.stringify({ decision }) });
      load();
    } catch (e: unknown) { setErr((e as Error).message); }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Approval Centre</h1>
        <p className="text-sm text-slate-400">
          Payments, publishing, outbound messages and deletions wait here for a human decision.
        </p>
      </div>
      <div className="flex gap-2">
        {["pending", "approved", "rejected", "all"].map((f) => (
          <button key={f} onClick={() => setFilter(f)}
            className={filter === f ? "btn-primary px-3 py-1.5 text-xs" : "btn-ghost px-3 py-1.5 text-xs"}>
            {f}
          </button>
        ))}
      </div>
      <ErrorNote message={err} />
      <Panel title={`${filter} requests`}>
        {items.length === 0 ? <Empty>Nothing here — agents are behaving. 🎉</Empty> : (
          <ul className="space-y-3">
            {items.map((a) => (
              <li key={a.id} className="rounded-xl border border-white/10 bg-white/5 p-4">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    <Badge tone={a.action_type === "payment" ? "hot" : "contacted"}>{a.action_type}</Badge>
                    <Badge tone={a.status}>{a.status}</Badge>
                  </div>
                  <span className="text-xs text-slate-500">{new Date(a.created_at).toLocaleString("en-IN")}</span>
                </div>
                <p className="mt-2 text-sm text-slate-200">{a.summary}</p>
                {a.status === "pending" && (
                  <div className="mt-3 flex gap-2">
                    <button className="btn-primary px-4 py-1.5 text-xs" onClick={() => decide(a.id, "approved")}>Approve</button>
                    <button className="btn-ghost px-4 py-1.5 text-xs !border-rose-500/40 !text-rose-300" onClick={() => decide(a.id, "rejected")}>Reject</button>
                  </div>
                )}
                {a.decided_by && <p className="mt-2 text-xs text-slate-500">Decided by {a.decided_by}</p>}
              </li>
            ))}
          </ul>
        )}
      </Panel>
    </div>
  );
}
