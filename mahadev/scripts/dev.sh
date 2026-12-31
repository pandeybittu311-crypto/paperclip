#!/usr/bin/env bash
# MAHADEV AI TECHNOLOGIES - local dev (macOS/Linux)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

echo "== MAHADEV AI TECHNOLOGIES dev =="

if [ ! -d "$ROOT/backend/.venv" ]; then
  echo "[1/3] creating backend venv"
  python3 -m venv "$ROOT/backend/.venv"
fi
echo "[2/3] installing backend deps"
"$ROOT/backend/.venv/bin/pip" install -q -r "$ROOT/backend/requirements.txt"
[ -f "$ROOT/backend/.env" ] || cp "$ROOT/backend/.env.example" "$ROOT/backend/.env"

echo "[3/3] starting services"
"$ROOT/backend/.venv/bin/uvicorn" app.main:app --port 8000 --reload &
(cd "$ROOT/frontend" && [ -d node_modules ] || npm install --no-audit --no-fund; npm run dev) &

echo
echo "Dashboard : http://localhost:3000  (login owner@mahadev.ai / Mahadev@2026)"
echo "API docs  : http://localhost:8000/docs"
wait
