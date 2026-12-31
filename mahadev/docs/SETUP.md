# SETUP & DEPLOYMENT — MAHADEV AI TECHNOLOGIES

Step-by-step, beginner-friendly (Hindi + English). Everything free-tier friendly.

## A. Local development (अभी चलाओ)

### Requirements
- Python 3.11+ (`python --version`)
- Node.js 18+ (`node -v`)
- No API keys needed to start (local AI engine works out of the box).

### Windows (PowerShell)
```powershell
cd mahadev
.\scripts\dev.ps1
```
Script क्या करता है: backend venv बनाता है → deps install → `.env` बनाता है →
uvicorn (:8000) + Next.js (:3000) start करता है.

### Linux/macOS
```bash
cd mahadev && ./scripts/dev.sh
```

### Verify (कैसे पता करें सब चल रहा है)
```bash
curl http://localhost:8000/api/health          # {"status":"ok"}
curl -s http://localhost:3000 | grep MAHADEV   # landing page
```
Login: `owner@mahadev.ai` / `Mahadev@2026`

### Run tests
```bash
cd backend && .venv/bin/python -m pytest      # 22 passed
cd frontend && npx next build                 # clean build
```

## B. Production deployment (Supabase + Render + Vercel + n8n)

### 1. Supabase (database — पहले से तैयार)
- This repo's schema is already applied to project `vsykleytkdjiiepbztag`
  (14 tables, 53 RLS policies, seeded org + packages).
- For a NEW project: Supabase dashboard → SQL Editor → paste
  `supabase/migrations/0001_init.sql` → Run. Done.
- Copy: Project Settings → Database → Connection string (URI, session pooler).
- Set backend env:
  - `DATABASE_URL=postgresql+psycopg://postgres.<ref>:<password>@aws-0-<region>.pooler.supabase.com:5432/postgres`
  - `SUPABASE_URL`, `SUPABASE_ANON_KEY`, `SUPABASE_JWT_SECRET` (if using Supabase Auth later)

### 2. Backend → Render (free tier)
- New → Web Service → connect GitHub repo → Root directory `mahadev/backend`
- Build: `pip install -r requirements.txt`
- Start: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Env: `DATABASE_URL`, `JWT_SECRET=<long random>`, `AI_PROVIDER=gemini`,
  `GEMINI_API_KEY=<key>` (free tier at aistudio.google.com), `RATE_LIMIT_PER_MINUTE=120`

### 3. Frontend → Vercel (free)
- Import repo → Root directory `mahadev/frontend`
- Env: `BACKEND_URL=https://<your-render-app>.onrender.com`
- The Next.js rewrite proxies `/api/*` to the backend — browser को backend का URL
  कभी नहीं देना पड़ता.

### 4. n8n (automation engine)
- Easiest: n8n cloud free trial, or self-host free:
  `docker run -it --rm -p 5678:5678 -v n8n_data:/home/node/.n8n docker.n8n.io/n8nio/n8n`
- Import all 8 files from `n8n/workflows/` (Workflows → Import from File).
- In n8n settings add env vars used by the blueprints:
  `BACKEND_URL=https://<backend>`, `MAHADEV_TOKEN=<JWT from agency login>`
- Dashboard → Workflows → **Sync n8n** button links workflow ids automatically.

### 5. WhatsApp Business (optional, when a client pays)
- Meta Business → WhatsApp Cloud API (free service conversations tier available).
- Put `WHATSAPP_TOKEN` + `WHATSAPP_PHONE_ID` in backend env; wire the webhook to the
  `wa_enquiry_to_crm` n8n flow. Outbound sends still go through the Approval Centre.

## C. Environment variables reference
See `backend/.env.example` — every variable is documented there.

## D. Backups & operations
- Supabase: daily backups on paid plans; for free tier run
  `pg_dump "$DATABASE_URL" > backup_$(date +%F).sql` weekly (cron).
- Monitor: `/api/health` uptime monitor (UptimeRobot free).
- Logs: Render/Vercel dashboards; agent runs stored in `agent_runs` table.
