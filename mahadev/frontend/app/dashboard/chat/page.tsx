"use client";

import { useEffect, useRef, useState } from "react";
import { api } from "@/lib/api";
import { Empty, ErrorNote } from "@/components/ui";

type Agent = { id: string; name: string; key: string; department: string };
type Msg = { id: string; role: string; content: string; created_at: string };

export default function Chat() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [agentId, setAgentId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Msg[]>([]);
  const [convoId, setConvoId] = useState<string | null>(null);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    api<Agent[]>("/api/agents").then((a) => {
      setAgents(a);
      if (a.length) setAgentId(a.find((x) => x.key === "ai_business_manager")?.id ?? a[0].id);
    }).catch((e) => setErr(String(e.message || e)));
  }, []);

  useEffect(() => { endRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  async function pickAgent(id: string) {
    setAgentId(id); setConvoId(null); setMessages([]);
  }


  async function send(e: React.FormEvent) {
    e.preventDefault();
    if (!input.trim() || !agentId) return;
    setBusy(true); setErr(null);
    const userMsg: Msg = { id: `local-${Date.now()}`, role: "user", content: input, created_at: new Date().toISOString() };
    setMessages((m) => [...m, userMsg]);
    const text = input;
    setInput("");
    try {
      let cid = convoId;
      if (!cid) {
        const convo = await api<{ id: string }>(
          `/api/chat/conversations?agent_id=${agentId}&channel=dashboard&title=${encodeURIComponent(text.slice(0, 40))}`,
          { method: "POST" });
        cid = convo.id;
        setConvoId(cid);
      }
      const res = await api<{ content: string; role: string; needs_approval: boolean }>(
        `/api/chat/conversations/${cid}/messages`, { method: "POST", body: JSON.stringify({ message: text }) });
      setMessages((m) => [...m, { id: `reply-${Date.now()}`, role: res.role, content: res.content, created_at: new Date().toISOString() }]);
    } catch (e: unknown) { setErr((e as Error).message); } finally { setBusy(false); }
  }

  return (
    <div className="flex h-[calc(100vh-8rem)] gap-4">
      <aside className="panel hidden w-60 shrink-0 overflow-y-auto p-3 lg:block">
        <p className="px-2 pb-2 text-xs font-semibold uppercase tracking-wider text-slate-400">AI Staff</p>
        <ul className="space-y-1">
          {agents.map((a) => (
            <li key={a.id}>
              <button onClick={() => pickAgent(a.id)}
                className={`w-full rounded-lg px-3 py-2 text-left text-sm transition ${
                  agentId === a.id ? "bg-teal-glow/15 font-semibold text-teal-soft" : "text-slate-400 hover:bg-white/5"}`}>
                {a.name}
              </button>
            </li>
          ))}
        </ul>
      </aside>

      <section className="panel flex min-w-0 flex-1 flex-col">
        <header className="border-b border-white/10 px-5 py-3">
          <p className="text-sm font-semibold text-white">
            {agents.find((a) => a.id === agentId)?.name ?? "AI Employee"}
          </p>
          <p className="text-xs text-slate-400">Memory: last 8 messages · governed actions queue approval</p>
        </header>
        <div className="flex-1 space-y-3 overflow-y-auto px-5 py-4">
          {messages.length === 0 && <Empty>Pick an AI employee and say hello — try “price kitna hai?” or “aaj ke priority batao”.</Empty>}
          {messages.map((m) => (
            <div key={m.id} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
              <div className={`max-w-[75%] whitespace-pre-wrap rounded-2xl px-4 py-2.5 text-sm ${
                m.role === "user" ? "bg-gradient-to-r from-teal-glow to-emerald-600 text-navy-950 font-medium"
                  : "border border-white/10 bg-white/5 text-slate-200"}`}>
                {m.role === "system" && "🛡️ "}
                {m.content}
              </div>
            </div>
          ))}
          {busy && <p className="text-xs text-slate-500">AI employee is thinking…</p>}
          <div ref={endRef} />
        </div>
        <ErrorNote message={err} />
        <form onSubmit={send} className="flex gap-2 border-t border-white/10 p-3">
          <input className="input flex-1" placeholder="Type a message…" value={input}
            onChange={(e) => setInput(e.target.value)} disabled={busy || !agentId} />
          <button className="btn-primary" disabled={busy || !agentId}>Send</button>
        </form>
      </section>
    </div>
  );
}
