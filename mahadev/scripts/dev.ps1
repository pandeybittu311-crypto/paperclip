# ============================================================
# MAHADEV AI TECHNOLOGIES - local dev (Windows PowerShell)
# Dev: backend (FastAPI :8000) + frontend (Next.js :3000)
# ============================================================

$ErrorActionPreference = "Stop"
$Root = Split-Path $PSScriptRoot -Parent

Write-Host "== MAHADEV AI TECHNOLOGIES dev ==" -ForegroundColor Cyan

# 1. Backend
Write-Host "`n[1/3] Backend: creating venv + installing deps (skip if already done)" -ForegroundColor Yellow
Push-Location "$Root\backend"
if (-not (Test-Path ".venv")) {
  python -m venv .venv
}
.\.venv\Scripts\pip install -q -r requirements.txt

# 2. Env file
if (-not (Test-Path ".env")) {
  Copy-Item ".env.example" ".env"
  Write-Host "  -> created backend\.env (edit AI keys when ready; local engine works without keys)" -ForegroundColor Green
}

Write-Host "`n[2/3] Starting backend on :8000" -ForegroundColor Yellow
Start-Process -NoNewWindow ".\.venv\Scripts\python.exe" -ArgumentList "-m","uvicorn","app.main:app","--port","8000","--reload"

# 3. Frontend
Write-Host "[3/3] Frontend: installing deps + starting on :3000" -ForegroundColor Yellow
Pop-Location
Push-Location "$Root\frontend"
if (-not (Test-Path "node_modules")) {
  npm install --no-audit --no-fund
}
Start-Process -NoNewWindow "npm" -ArgumentList "run","dev"
Pop-Location

Write-Host "`nDONE:" -ForegroundColor Green
Write-Host "  Agency site + dashboard : http://localhost:3000"
Write-Host "  API docs (Swagger)      : http://localhost:8000/docs"
Write-Host "  Demo login              : owner@mahadev.ai / Mahadev@2026"
