"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { Badge, Empty, ErrorNote, Panel } from "@/components/ui";

type WF = {
  id: string; key: string; name: string; description: string; is_active: boolean;
  run_count: number; success_count: number; last_run_at: string | null;
};

export default function Workflows() {
  const [items, setItems] = useState<WF[]>([]);
  const [err, setErr] = useState<string | null>(null);
  const [testing, setTesting] = useState<string | null>(null);
  const [results, setResults] = useState<Record<string, string>>({});

  async function load() {
    try { setItems(await api<WF[]>("/api/workflows")); } catch (e: unknown) { setErr((e as Error).message); }
  }
  useEffect(() => { load(); }, []);

  async function toggle(w: WF) {
    await api(`/api/workflows/${w.id}`, { method: "PATCH", body: JSON.stringify({ is_active: !w.is_active }) });
    load();
  }

  async function test(w: WF) {
    setTesting(w.id); setErr(null);
    try {
      const res = await api<{ result: { mode: string } }>(`/api/workflows/${w.id}/test-run`, { method: "POST" });
      setResults((r) => ({ ...r, [w.id]: `Test run OK (${res.result.mode})` }));
      load();
    } catch (e: unknown) { setErr((e as Error).message); } finally { setTesting(null); }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Workflow Automation Library</h1>
        <p className="text-sm text-slate-400">
          n8n-based flows. JSON blueprints live in <code className="text-teal-soft">mahadev/n8n/workflows</code> — import them into n8n, then connect via Sync.
        </p>
      </div>
      <ErrorNote message={err} />
      <div className="grid gap-4 lg:grid-cols-2">
        {items.length === 0 && <Empty>Loading workflows…</Empty>}
        {items.map((w) => (
          <Panel key={w.id} title={w.name}
            action={<Badge tone={w.is_active ? "done" : "todo"}>{w.is_active ? "active" : "inactive"}</Badge>}>
            <p className="text-sm leading-relaxed text-slate-300">{w.description}</p>
            <div className="mt-3 flex items-center gap-4 text-xs text-slate-400">
              <span>Runs: <b className="text-slate-200">{w.run_count}</b></span>
              <span>OK: <b className="text-emerald-300">{w.success_count}</b></span>
              <span>Last: {w.last_run_at ? new Date(w.last_run_at).toLocaleString("en-IN") : "—"}</span>
            </div>
            <div className="mt-4 flex gap-2">
              <button className="btn-primary flex-1" onClick={() => toggle(w)}>{w.is_active ? "Deactivate" : "Activate"}</button>
              <button className="btn-ghost" onClick={() => test(w)} disabled={testing === w.id}>
                {testing === w.id ? "Running…" : "Test run"}
              </button>
            </div>
            {results[w.id] && <p className="mt-2 text-xs text-teal-soft">{results[w.id]}</p>}
          </Panel>
        ))}
      </div>
    </div>
  );
}
