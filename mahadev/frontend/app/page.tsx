import Link from "next/link";

const DIVISIONS = [
  { icon: "🌐", name: "Digital Products", desc: "Websites, booking systems, billing + inventory apps, school management, custom SaaS." },
  { icon: "🤖", name: "AI Agents", desc: "12 ready AI employees: receptionist, WhatsApp agent, sales, marketing, finance, inventory and more." },
  { icon: "⚙️", name: "Workflow Automation", desc: "n8n-powered flows: enquiry → AI reply → CRM → invoice → reminder, hands-free." },
  { icon: "🏢", name: "Digital Transformation", desc: "QR experiences, digital catalogs, online payments, paperless operations for local shops." },
  { icon: "📈", name: "Marketing & Growth", desc: "AI content, local SEO, Google Business optimization, review automation, campaigns." },
];

const PACKAGES = [
  { name: "Starter Digital Upgrade", price: "₹2,999 – ₹5,999", items: ["5-page website", "Google Business setup", "WhatsApp catalogue", "QR digital experience"] },
  { name: "Business Automation", price: "₹7,999 – ₹14,999", items: ["n8n workflow library", "CRM + pipelines", "WhatsApp AI agent", "Online booking system"] },
  { name: "AI Business Transformation", price: "₹19,999 – ₹39,999", items: ["Custom web app", "3 AI agents included", "Owner dashboard", "3 months optimization"] },
];

export default function Landing() {
  return (
    <main className="mx-auto max-w-6xl px-5 pb-20 pt-6">
      <nav className="flex items-center justify-between py-4">
        <div className="flex items-center gap-3">
          <span className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-teal-glow to-grape-500 text-lg font-black text-navy-950">म</span>
          <div>
            <p className="text-sm font-bold tracking-wide text-white">MAHADEV AI TECHNOLOGIES</p>
            <p className="text-[11px] text-slate-400">AI Automation &amp; Digital Transformation Agency</p>
          </div>
        </div>
        <Link href="/login" className="btn-primary">Agency Login →</Link>
      </nav>

      <section className="mt-14 text-center">
        <p className="mx-auto mb-4 inline-flex rounded-full border border-teal-glow/30 bg-teal-glow/10 px-4 py-1 text-xs font-semibold text-teal-soft">
          Service First → Productized Services → SaaS Platform
        </p>
        <h1 className="mx-auto max-w-3xl text-4xl font-extrabold leading-tight text-white sm:text-5xl">
          Give every local business an <span className="bg-gradient-to-r from-teal-soft to-grape-400 bg-clip-text text-transparent">AI workforce</span>
        </h1>
        <p className="mx-auto mt-5 max-w-2xl text-base text-slate-400">
          Shops, schools, clinics, restaurants, salons, real estate — we build the digital systems and AI
          employees that answer customers, book appointments, send bills and grow revenue, 24×7.
        </p>
        <div className="mt-8 flex flex-wrap items-center justify-center gap-3">
          <Link href="/login" className="btn-primary px-6 py-3 text-base">Open Agency OS</Link>
          <a href="#packages" className="btn-ghost px-6 py-3 text-base">View Packages</a>
        </div>
      </section>

      <section className="mt-16 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {DIVISIONS.map((d) => (
          <div key={d.name} className="panel p-6">
            <div className="mb-3 grid h-11 w-11 place-items-center rounded-xl bg-white/5 text-2xl">{d.icon}</div>
            <h3 className="font-bold text-white">{d.name}</h3>
            <p className="mt-2 text-sm leading-relaxed text-slate-400">{d.desc}</p>
          </div>
        ))}
        <div className="panel border-teal-glow/30 bg-gradient-to-br from-teal-glow/10 to-grape-500/10 p-6">
          <h3 className="font-bold text-white">Free Automation Audit</h3>
          <p className="mt-2 text-sm leading-relaxed text-slate-300">
            We visit, audit your daily manual work, and show exactly where AI + automation saves hours and wins customers.
          </p>
          <p className="mt-3 text-sm font-semibold text-teal-soft">WhatsApp: +91-9XXXXXXXXX</p>
        </div>
      </section>

      <section id="packages" className="mt-20">
        <h2 className="text-center text-2xl font-bold text-white">Productized Packages</h2>
        <p className="mt-2 text-center text-sm text-slate-400">Transparent pricing. Human-approved automation. Monthly care plans.</p>
        <div className="mt-8 grid gap-5 md:grid-cols-3">
          {PACKAGES.map((p, i) => (
            <div key={p.name} className={`panel p-6 ${i === 1 ? "border-teal-glow/40 shadow-glow" : ""}`}>
              {i === 1 && <p className="mb-2 text-xs font-bold uppercase tracking-wider text-teal-soft">Most Popular</p>}
              <h3 className="font-bold text-white">{p.name}</h3>
              <p className="mt-2 text-xl font-extrabold text-teal-soft">{p.price}</p>
              <ul className="mt-4 space-y-2 text-sm text-slate-300">
                {p.items.map((it) => <li key={it}>✓ {it}</li>)}
              </ul>
            </div>
          ))}
        </div>
      </section>

      <footer className="mt-20 border-t border-white/10 pt-6 text-center text-xs text-slate-500">
        MAHADEV AI TECHNOLOGIES · India first, then global · Built with Next.js · FastAPI · Supabase · n8n · Gemini
      </footer>
    </main>
  );
}
