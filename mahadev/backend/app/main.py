"""FastAPI application entrypoint."""
import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .routes import (agents, approvals, auth, chat, dashboard, invoices,
                     leads, projects, tasks, workflows)
from .seed import seed
from .database import SessionLocal

logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="MAHADEV AI TECHNOLOGIES - Agency OS",
    version="1.0.0",
    description="AI Automation Agency operating system: CRM, AI workforce, "
                "workflow automation, approvals and client delivery.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten with ALLOWED_ORIGINS in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    from .security import rate_limit
    if request.url.path.startswith("/api"):
        await rate_limit(request)
    return await call_next(request)


@app.exception_handler(Exception)
async def unhandled(_, exc: Exception):
    logging.exception("unhandled error")
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.on_event("startup")
def startup() -> None:
    db = SessionLocal()
    try:
        counts = seed(db)
        if counts.get("orgs"):
            logging.info("seeded MAHADEV agency: %s", counts)
    finally:
        db.close()


for router_mod in (auth, leads, agents, approvals, chat, dashboard,
                   invoices, projects, tasks, workflows):
    app.include_router(router_mod.router)


@app.get("/")
def root():
    return {
        "service": "MAHADEV AI TECHNOLOGIES - Agency OS",
        "status": "ok",
        "docs": "/docs",
        "api": "/api/health",
        "dashboard": "port 3000 (Next.js)",
        "login": "owner@mahadev.ai / Mahadev@2026 (seeded demo owner)",
    }


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "mahadev-agency-os", "version": app.version}
