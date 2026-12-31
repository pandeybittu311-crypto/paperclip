"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { api, setAuth, type Token } from "@/lib/api";
import { ErrorNote } from "@/components/ui";

export default function Login() {
  const router = useRouter();
  const [email, setEmail] = useState("owner@mahadev.ai");
  const [password, setPassword] = useState("Mahadev@2026");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const token = await api<Token>("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      setAuth(token);
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="grid min-h-screen place-items-center px-4">
      <form onSubmit={submit} className="panel w-full max-w-md p-8">
        <div className="mb-6 text-center">
          <span className="mx-auto mb-3 grid h-14 w-14 place-items-center rounded-2xl bg-gradient-to-br from-teal-glow to-grape-500 text-2xl font-black text-navy-950">म</span>
          <h1 className="text-xl font-bold text-white">MAHADEV AI TECHNOLOGIES</h1>
          <p className="mt-1 text-sm text-slate-400">Agency Operating System</p>
        </div>
        <label className="mb-1 block text-xs font-semibold uppercase tracking-wider text-slate-400">Email</label>
        <input className="input mb-4" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <label className="mb-1 block text-xs font-semibold uppercase tracking-wider text-slate-400">Password</label>
        <input className="input mb-2" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        <ErrorNote message={error} />
        <button className="btn-primary mt-5 w-full py-2.5" disabled={busy}>
          {busy ? "Signing in…" : "Sign In"}
        </button>
        <p className="mt-4 text-center text-xs text-slate-500">
          Demo seeded owner: owner@mahadev.ai / Mahadev@2026
        </p>
      </form>
    </main>
  );
}
