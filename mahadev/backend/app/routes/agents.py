"""AI workforce management + supervised agent runs."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Agent, AgentRun, AuditLog, User
from ..orchestrator import orchestrator
from ..schemas import AgentIn, AgentRunIn
from ..security import get_current_user

router = APIRouter(prefix="/api/agents", tags=["agents"])


@router.get("")
def list_agents(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    agents = (db.query(Agent).filter_by(org_id=user.org_id)
              .order_by(Agent.department, Agent.name).all())
    out = []
    for a in agents:
        runs = (db.query(AgentRun).filter_by(agent_id=a.id)
                .order_by(AgentRun.created_at.desc()).limit(50).all())
        ok = sum(1 for r in runs if r.status == "succeeded")
        out.append({"id": a.id, "key": a.key, "name": a.name, "department": a.department,
                    "role": a.role, "tools": a.tools, "requires_approval": a.requires_approval,
                    "is_active": a.is_active,
                    "metrics": {"runs_50": len(runs), "success_rate":
                                round(ok / len(runs) * 100) if runs else None,
                                "avg_latency_ms":
                                round(sum(r.latency_ms for r in runs) / len(runs)) if runs else None}})
    return out


@router.post("", status_code=201)
def create_agent(payload: AgentIn, user: User = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    if db.query(Agent).filter_by(org_id=user.org_id, key=payload.key).count():
        raise HTTPException(409, "Agent key already exists for this org")
    agent = Agent(org_id=user.org_id, **payload.model_dump())
    db.add(agent)
    db.add(AuditLog(org_id=user.org_id, actor=user.email, action="agent.created",
                    entity="agent", entity_id=agent.id))
    db.commit()
    return {"id": agent.id, "key": agent.key}


@router.patch("/{agent_id}")
def update_agent(agent_id: str, is_active: bool | None = None,
                 requires_approval: bool | None = None,
                 user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    agent = db.query(Agent).filter_by(id=agent_id, org_id=user.org_id).first()
    if not agent:
        raise HTTPException(404, "Agent not found")
    if is_active is not None:
        agent.is_active = is_active
    if requires_approval is not None:
        agent.requires_approval = requires_approval
    db.add(AuditLog(org_id=user.org_id, actor=user.email, action="agent.updated",
                    entity="agent", entity_id=agent_id,
                    meta={"is_active": is_active, "requires_approval": requires_approval}))
    db.commit()
    return {"id": agent.id, "is_active": agent.is_active,
            "requires_approval": agent.requires_approval}


@router.post("/{agent_id}/run")
async def run_agent(agent_id: str, payload: AgentRunIn,
                    user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    agent = db.query(Agent).filter_by(id=agent_id, org_id=user.org_id).first()
    if not agent:
        raise HTTPException(404, "Agent not found")
    if not agent.is_active:
        raise HTTPException(409, "Agent is paused")
    run = await orchestrator.run_agent(db, user.org_id, agent, payload.input_text,
                                       task_id=payload.task_id)
    db.add(AuditLog(org_id=user.org_id, actor=f"agent:{agent.key}", action="agent.run",
                    entity="agent_run", entity_id=run.id))
    db.commit()
    return {"id": run.id, "output_text": run.output_text, "status": run.status,
            "latency_ms": run.latency_ms,
            "needs_approval": run.status == "awaiting_approval"}


@router.get("/{agent_id}/runs")
def agent_runs(agent_id: str, limit: int = 50,
               user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    runs = (db.query(AgentRun).filter_by(agent_id=agent_id, org_id=user.org_id)
            .order_by(AgentRun.created_at.desc()).limit(min(limit, 200)).all())
    return [{"id": r.id, "status": r.status, "input": r.input_text[:200],
             "output": r.output_text[:500], "latency_ms": r.latency_ms,
             "created_at": r.created_at} for r in runs]
