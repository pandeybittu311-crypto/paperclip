"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { Badge, Empty, ErrorNote, Panel } from "@/components/ui";

type Agent = {
  id: string; key: string; name: string; department: string; role: string;
  tools: string[]; requires_approval: boolean; is_active: boolean;
  metrics: { runs_50: number; success_rate: number | null; avg_latency_ms: number | null };
};

const DEPT_ORDER = ["management", "sales", "development", "automation", "marketing", "customer_success"];

export default function Agents() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [err, setErr] = useState<string | null>(null);
  const [running, setRunning] = useState<string | null>(null);
  const [outputs, setOutputs] = useState<Record<string, { text: string; status: string }>>({});
  const [inputs, setInputs] = useState<Record<string, string>>({});

  async function load() {
    try { setAgents(await api<Agent[]>("/api/agents")); } catch (e: unknown) { setErr((e as Error).message); }
  }
  useEffect(() => { load(); }, []);

  async function toggle(a: Agent, patch: { is_active?: boolean; requires_approval?: boolean }) {
    const params = new URLSearchParams();
    if (patch.is_active !== undefined) params.set("is_active", String(patch.is_active));
    if (patch.requires_approval !== undefined) params.set("requires_approval", String(patch.requires_approval));
    await api(`/api/agents/${a.id}?${params.toString()}`, { method: "PATCH" });
    load();
  }

  async function run(a: Agent) {
    const input = (inputs[a.id] ?? "").trim();
    if (!input) return;
    setRunning(a.id); setErr(null);
    try {
      const res = await api<{ output_text: string; status: string; needs_approval: boolean }>(
        `/api/agents/${a.id}/run`, { method: "POST", body: JSON.stringify({ input_text: input }) });
      setOutputs((o) => ({ ...o, [a.id]: { text: res.output_text, status: res.status } }));
      setInputs((i) => ({ ...i, [a.id]: "" }));
      load();
    } catch (e: unknown) { setErr((e as Error).message); } finally { setRunning(null); }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">AI Employees</h1>
        <p className="text-sm text-slate-400">
          12 client-facing agents + internal workforce. Governed tools queue an approval before anything is sent.
        </p>
      </div>
      <ErrorNote message={err} />
      {agents.length === 0 ? <Empty>Loading AI workforce…</Empty> : (
        <div className="grid gap-4 lg:grid-cols-2">
          {agents.map((a) => (
            <Panel key={a.id}
              title={`${a.name}`}
              action={
                <div className="flex items-center gap-2">
                  {a.requires_approval && <Badge tone="pending">approval-gated</Badge>}
                  <Badge tone={a.is_active ? "done" : "blocked"}>{a.is_active ? "active" : "paused"}</Badge>
                </div>
              }>
              <p className="text-sm leading-relaxed text-slate-300">{a.role}</p>
              <div className="mt-3 flex flex-wrap gap-1.5">
                {(a.tools ?? []).map((t) => (
                  <span key={t} className="rounded-md border border-white/10 bg-white/5 px-2 py-0.5 text-[11px] text-slate-300">{t}</span>
                ))}
              </div>
              <div className="mt-3 flex items-center gap-4 text-xs text-slate-400">
                <span>Dept: <b className="text-slate-200">{a.department}</b></span>
                {a.metrics.success_rate !== null && <span>Success: <b className="text-emerald-300">{a.metrics.success_rate}%</b></span>}
                {a.metrics.avg_latency_ms !== null && <span>Latency: <b className="text-slate-200">{a.metrics.avg_latency_ms}ms</b></span>}
              </div>
              <div className="mt-4 flex gap-2">
                <input className="input flex-1" placeholder={`Task for ${a.name}…`} value={inputs[a.id] ?? ""}
                  onChange={(e) => setInputs({ ...inputs, [a.id]: e.target.value })}
                  onKeyDown={(e) => e.key === "Enter" && run(a)} />
                <button className="btn-primary" disabled={running === a.id || !a.is_active}
                  onClick={() => run(a)}>{running === a.id ? "…" : "Run"}</button>
              </div>
              <div className="mt-2 flex gap-2 text-xs">
                <button className="text-slate-400 hover:text-slate-200"
                  onClick={() => toggle(a, { is_active: !a.is_active })}>
                  {a.is_active ? "Pause" : "Resume"}
                </button>
                <span className="text-slate-600">·</span>
                <button className="text-slate-400 hover:text-slate-200"
                  onClick={() => toggle(a, { requires_approval: !a.requires_approval })}>
                  {a.requires_approval ? "Disable approval gate" : "Enable approval gate"}
                </button>
              </div>
              {outputs[a.id] && (
                <div className={`mt-3 rounded-xl border px-3 py-2 text-sm ${
                  outputs[a.id].status === "awaiting_approval"
                    ? "border-amber-500/30 bg-amber-500/10 text-amber-200"
                    : "border-teal-glow/30 bg-teal-glow/10 text-teal-soft"}`}>
                  {outputs[a.id].status === "awaiting_approval" ? "🛡️ Queued for your approval → " : "🤖 "}
                  {outputs[a.id].text}
                </div>
              )}
            </Panel>
          ))}
        </div>
      )}
    </div>
  );
}
