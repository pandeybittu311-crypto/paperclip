"use client";

import { useEffect, useState } from "react";
import { api, shortDate } from "@/lib/api";
import { Badge, Empty, ErrorNote, Panel } from "@/components/ui";

type Task = {
  id: string; title: string; detail: string; status: string;
  project_id: string | null; assignee_agent_id: string | null; due_at: string | null;
};

const COLUMNS: { key: string; label: string }[] = [
  { key: "todo", label: "To Do" }, { key: "doing", label: "In Progress" },
  { key: "blocked", label: "Blocked" }, { key: "done", label: "Done" },
];

export default function Tasks() {
  const [items, setItems] = useState<Task[]>([]);
  const [err, setErr] = useState<string | null>(null);
  const [title, setTitle] = useState("");

  async function load() {
    try { setItems(await api<Task[]>("/api/tasks")); } catch (e: unknown) { setErr((e as Error).message); }
  }
  useEffect(() => { load(); }, []);

  async function create(e: React.FormEvent) {
    e.preventDefault();
    if (!title.trim()) return;
    try { await api("/api/tasks", { method: "POST", body: JSON.stringify({ title }) }); setTitle(""); load(); }
    catch (e: unknown) { setErr((e as Error).message); }
  }

  async function move(t: Task, status: string) {
    await api(`/api/tasks/${t.id}/status`, { method: "PATCH", body: JSON.stringify({ status }) });
    load();
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Task Board</h1>
        <p className="text-sm text-slate-400">Work items can be assigned to AI employees by id.</p>
      </div>
      <form onSubmit={create} className="flex gap-2">
        <input className="input flex-1" placeholder="New task title…" value={title} onChange={(e) => setTitle(e.target.value)} />
        <button className="btn-primary">Add task</button>
      </form>
      <ErrorNote message={err} />
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {COLUMNS.map((c) => (
          <Panel key={c.key} title={`${c.label} (${items.filter((t) => t.status === c.key).length})`}>
            <div className="space-y-3">
              {items.filter((t) => t.status === c.key).length === 0 && <Empty>—</Empty>}
              {items.filter((t) => t.status === c.key).map((t) => (
                <div key={t.id} className="rounded-xl border border-white/10 bg-white/5 p-3">
                  <p className="text-sm font-medium text-slate-100">{t.title}</p>
                  {t.due_at && <p className="mt-1 text-[11px] text-slate-500">Due {shortDate(t.due_at)}</p>}
                  <div className="mt-2 flex flex-wrap gap-1">
                    {COLUMNS.filter((c2) => c2.key !== t.status).map((c2) => (
                      <button key={c2.key} onClick={() => move(t, c2.key)}
                        className="rounded-md bg-white/5 px-2 py-0.5 text-[10px] text-slate-400 hover:bg-white/10 hover:text-slate-200">
                        → {c2.label}
                      </button>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </Panel>
        ))}
      </div>
    </div>
  );
}
