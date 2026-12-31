"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { clearAuth, getToken } from "@/lib/api";

const NAV = [
  { href: "/dashboard", label: "Overview", icon: "📊" },
  { href: "/dashboard/leads", label: "Leads & Pipeline", icon: "🎯" },
  { href: "/dashboard/agents", label: "AI Employees", icon: "🤖" },
  { href: "/dashboard/workflows", label: "Workflows", icon: "⚙️" },
  { href: "/dashboard/approvals", label: "Approval Centre", icon: "🛡️" },
  { href: "/dashboard/projects", label: "Projects", icon: "📦" },
  { href: "/dashboard/tasks", label: "Tasks", icon: "✅" },
  { href: "/dashboard/invoices", label: "Revenue & Invoices", icon: "💰" },
  { href: "/dashboard/chat", label: "Talk to AI Staff", icon: "💬" },
];

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const pathname = usePathname();
  const [ready, setReady] = useState(false);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    if (!getToken()) router.replace("/login");
    else setReady(true);
  }, [router]);

  if (!ready) return <div className="grid min-h-screen place-items-center text-slate-500">Loading…</div>;

  return (
    <div className="flex min-h-screen">
      {/* Sidebar */}
      <aside className={`fixed inset-y-0 left-0 z-30 w-64 transform border-r border-white/10 bg-navy-950/80 backdrop-blur-md transition-transform lg:static lg:translate-x-0 ${open ? "translate-x-0" : "-translate-x-full"}`}>
        <div className="flex items-center gap-3 px-5 py-5">
          <span className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-teal-glow to-grape-500 text-lg font-black text-navy-950">म</span>
          <div>
            <p className="text-sm font-bold text-white">MAHADEV AI</p>
            <p className="text-[11px] text-slate-400">Agency OS v1.0</p>
          </div>
        </div>
        <nav className="mt-2 space-y-1 px-3 pb-6">
          {NAV.map((n) => {
            const active = pathname === n.href;
            return (
              <Link key={n.href} href={n.href} onClick={() => setOpen(false)}
                className={`flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm transition ${
                  active ? "bg-gradient-to-r from-teal-glow/15 to-grape-500/10 font-semibold text-white ring-1 ring-teal-glow/30"
                         : "text-slate-400 hover:bg-white/5 hover:text-slate-200"}`}>
                <span>{n.icon}</span>{n.label}
              </Link>
            );
          })}
        </nav>
        <div className="absolute inset-x-0 bottom-0 border-t border-white/10 p-4">
          <button
            onClick={() => { clearAuth(); router.push("/login"); }}
            className="btn-ghost w-full text-xs">Sign out</button>
        </div>
      </aside>

      {open && <div className="fixed inset-0 z-20 bg-black/50 lg:hidden" onClick={() => setOpen(false)} />}

      {/* Main */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-10 flex items-center justify-between border-b border-white/10 bg-navy-900/70 px-5 py-3 backdrop-blur-md">
          <button className="btn-ghost px-3 py-1.5 lg:hidden" onClick={() => setOpen(true)}>☰</button>
          <p className="hidden text-sm text-slate-400 lg:block">
            AI automation with <span className="text-teal-soft font-semibold">human approval</span> for sensitive actions
          </p>
          <Link href="/" className="text-xs text-slate-500 hover:text-slate-300">agency site ↗</Link>
        </header>
        <main className="mx-auto w-full max-w-7xl flex-1 px-5 py-6">{children}</main>
      </div>
    </div>
  );
}
