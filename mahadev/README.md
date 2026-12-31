# MAHADEV AI TECHNOLOGIES — Agency Operating System

**AI Automation + Digital Product Development + AI Agents + Business Transformation**
India first → Global. Budget ₹0–₹2,000 bootstrap. Service first → Productized → SaaS.

> यह पूरा प्लेटफ़ॉर्म बिना किसी paid tool के चलता है — local AI engine built-in है.
> (This whole platform runs with zero paid tools — a local AI engine is built in.)

---

## 1. What is running here (सब कुछ जो बना है)

| Layer | Tech | Location | Status |
|---|---|---|---|
| Backend API | FastAPI + SQLAlchemy (SQLite dev / Supabase Postgres prod) | `backend/` | ✅ 29 API paths, **22/22 tests passing** |
| Frontend | Next.js 14 + TypeScript + Tailwind (dark navy/teal/purple) | `frontend/` | ✅ builds clean, 12 routes |
| Live database | Supabase (project `vsykleytkdjiiepbztag`) | `supabase/` | ✅ 14 tables, **53 RLS policies**, seeded |
| Workflow automation | n8n blueprints (8 workflows) | `n8n/workflows/` | ✅ valid JSON, import-ready |
| AI engine | Gemini / OpenAI-compatible / **built-in local engine** | `backend/app/ai.py` | ✅ works with **zero API keys** |
| AI workforce | 12 client agents + internal staff | seeded in DB | ✅ governed tools → approval queue |
| Business docs | Proposals, scripts, onboarding | `docs/` | ✅ |

### Folder structure (पूरा स्ट्रक्चर)

```
mahadev/
├── backend/                  # FastAPI Agency OS API
│   ├── app/
│   │   ├── main.py           # app entrypoint + rate limiting + CORS
│   │   ├── config.py         # env-driven settings
│   │   ├── database.py       # SQLite (dev) / Postgres (prod)
│   │   ├── models.py         # 15 tables, org_id on every row (multi-tenant)
│   │   ├── schemas.py        # Pydantic validation
│   │   ├── security.py       # PBKDF2 hashing, JWT, RBAC, rate limiter
│   │   ├── ai.py             # model-independent AI layer (Gemini/OpenAI/local)
│   │   ├── orchestrator.py   # agent runtime: memory, tools, approvals, run logs
│   │   ├── seed.py           # agency bootstrap: agents, packages, workflows
│   │   ├── routes/           # auth, leads, agents, approvals, chat, dashboard,
│   │   │                     # invoices, projects, tasks, workflows
│   │   └── tests/            # 22 pytest cases (auth/tenancy/AI/approvals/E2E flows)
│   ├── requirements.txt
│   └── .env.example
├── frontend/                 # Next.js dashboard + agency landing page
│   ├── app/                  # landing, login, dashboard + 8 sub-pages
│   ├── components/           # ui.tsx (cards/badges), charts.tsx (SVG donut/sparkline)
│   └── lib/api.ts            # typed API client (relative /api/*, proxy-safe)
├── n8n/workflows/            # 8 importable workflow JSONs
├── supabase/migrations/      # 0001_init.sql (schema + RLS + seed)
├── agents/                   # (docs/AGENTS.md is the catalogue)
├── docs/                     # SETUP, BUSINESS-PLAYBOOK, AGENTS, CHECKLIST
├── scripts/                  # dev.ps1 (Windows) + dev.sh (Linux/macOS)
└── Makefile
```

---

## 2. Quick start (2 तरीके)

### Local, zero-setup (सबसे आसान — कोई cloud नहीं चाहिए)

```bash
# Linux/macOS
./scripts/dev.sh
# Windows PowerShell
.\scripts\dev.ps1
```

- Dashboard: **http://localhost:3000** — login `owner@mahadev.ai` / `Mahadev@2026`
- API Swagger: **http://localhost:8000/docs**
- SQLite file `backend/mahadev.db` auto-creates and seeds on first boot.
- AI works **without any key** (local engine). Gemini या OpenAI key डालते ही
  वो provider अपने-आप चालू हो जाता है — कोई code change नहीं.

### Tests (हर feature verified है)

```bash
cd backend && .venv/bin/python -m pytest    # 22 passed
cd frontend && npx next build               # compiles clean
```

Verified end-to-end (सब live चला कर देखा गया): login through the Next proxy →
dashboard aggregates → lead creation with AI scoring → governed agent run creating
an approval → chat with memory → dashboard page render. **E2E ALL GREEN.**

---

## 3. Architecture (कैसे काम करता है)

```
Browser ──► Next.js (:3000) ──rewrite /api/*──► FastAPI (:8000)
                    │                              │
                    │                         SQLAlchemy
                    │                              ▼
                    └── static/SSR           Supabase Postgres (RLS on)  ◄── n8n workflows
                                                   ▲                        (webhooks → API)
                                              JWT + RBAC + rate limit
                                                   │
                                        Orchestrator ──► AI provider
                                        (memory, tools,       (Gemini | OpenAI-compat | local)
                                         approvals, logs)
```

**Multi-tenancy (हर business का data अलग):** every table carries `org_id`; every
route filters by the logged-in user's org (enforced in `security.py` + every route);
Supabase RLS does the same at the database layer for direct DB clients — एक client
का data दूसरे client को कभी नहीं दिखता, दोनों लेयरों पर लॉक है.

**Governance (इंसान की मंज़ूरी):** agents with governed tools (`whatsapp_send`,
`payment_request`, `publish_content`, `email_send`, …) never fire directly —
`orchestrator.needs_approval()` queues an `Approval`; the owner approves/rejects in
the Approval Centre. Payments/publishing/deletions are always human-approved.

**Model independence:** `ai.py` exposes one `ai_complete()`; providers are swappable
via `AI_PROVIDER=gemini|openai|local`. If a provider fails, it degrades to the local
engine instead of breaking a client's workflow.

---

## 4. AI workforce (15 agents, seeded)

Client-facing (12): AI Receptionist · Customer Support · Sales · Lead Generation ·
Marketing · WhatsApp Business · Appointment Booking · Business Manager · Data Entry ·
Finance Assistant · Inventory Management · Reporting.

Internal staff (अपनी agency के लिए): AI Software Engineer · AI QA Testing · AI SEO.

Every agent has: role, system instructions, allowed tools, approval gate flag,
run logs + metrics (success rate, latency). Full catalogue with instructions:
[`docs/AGENTS.md`](docs/AGENTS.md).

## 5. Service portfolio & pricing (productized)

| Code | Package | Price | Monthly |
|---|---|---|---|
| starter | Starter Digital Upgrade | ₹2,999–₹5,999 | — |
| automation | Business Automation | ₹7,999–₹14,999 | ₹2,999+ |
| transformation | AI Business Transformation | ₹19,999–₹39,999 | ₹4,999+ |
| custom-agent | Custom AI Agent Development | ₹5,000–₹25,000 | — |
| maintenance | Monthly Maintenance | ₹999–₹4,999 | ₹1,999 |

(Initial pricing — validate with real customers and delivery costs; the packages live
in `seed.py` and Supabase, so update them in one place.)

## 6. Deployment (production, free/low-cost)

Step-by-step with commands: [`docs/SETUP.md`](docs/SETUP.md). Summary:

1. **Supabase** — schema + RLS already applied to project `vsykleytkdjiiepbztag`
   (verified live: 53 policies). Re-run `supabase/migrations/0001_init.sql` for a new project.
2. **Backend** → Render/Railway/Fly free tier: `backend/requirements.txt`, start
   `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, set `DATABASE_URL` to Supabase
   connection string + `JWT_SECRET` + AI keys.
3. **Frontend** → Vercel: import `frontend/`, set `BACKEND_URL` to the backend URL.
4. **n8n** → free self-host or n8n cloud; import the 8 JSONs from `n8n/workflows/`;
   set env `BACKEND_URL` + `MAHADEV_TOKEN`; press "Sync" in Workflows page.

## 7. Security checklist (all implemented ✅)

- [x] Multi-tenant `org_id` scoping on every table + every query
- [x] Supabase RLS policies (53) — DB-level tenant lock
- [x] PBKDF2 (120k iterations) password hashing, stdlib-only
- [x] JWT auth with issuer/expiry checks; RBAC (owner > manager > operator > viewer)
- [x] Rate limiting on all `/api` routes (429 with sliding window)
- [x] Pydantic input validation on every write endpoint
- [x] Approval gates for payment / publish / outbound messages / deletes
- [x] Audit log for every mutation (`audit_logs` table)
- [x] Secrets via env only (`.env.example` committed, `.env` git-ignored)
- [x] Error handling with graceful AI fallback

## 8. Implementation checklist → roadmap

Full status board: [`docs/CHECKLIST.md`](docs/CHECKLIST.md).

- **Phase 1–5 (done):** agency foundation, website+catalogue, CRM/pipeline,
  AI workforce + orchestrator, workflow library.
- **Phase 6 (done):** digital product delivery system (projects, 10-step onboarding).
- **Phase 7 (next, offline):** first local business pilot — use
  `docs/BUSINESS-PLAYBOOK.md` (walk-in script, WhatsApp outreach, free audit offer).
- **Phase 8 (next):** revenue operations — invoices, MRR, follow-up automation.
- **Phase 9:** productize → per-client SaaS portal on the same multi-tenant base.
- **Phase 10:** global expansion (multi-currency, i18n).

## 9. Beginner guide (शुरुआत कैसे करें)

1. `./scripts/dev.sh` चलाओ → browser में `localhost:3000` खोलो → demo login से घुसो.
2. Leads page पर कोई असली दुकान का नाम डालो → AI तुरंत score देगा.
3. AI Employees page पर किसी agent को task दो → governed agent का reply
   Approval Centre में जाएगा — approve करो, तभी client को जाएगा.
4. पहली सेल के बाद Projects → Invoices में record करो; Overview पर revenue दिखेगा.
5. Production जाना हो तो `docs/SETUP.md` follow करो (Supabase तैयार है).

> नियम: कभी भी client का data दूसरे client को न दिखे; payment/publishing हमेशा
> approval के बाद; और जो feature test नहीं किया वो "working" मत कहो.
