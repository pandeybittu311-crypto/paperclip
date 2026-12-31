"""Workflow automation library + n8n status sync."""
import datetime as dt

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..config import get_settings
from ..database import get_db
from ..models import AuditLog, User, Workflow
from ..schemas import WorkflowToggleIn
from ..security import get_current_user

router = APIRouter(prefix="/api/workflows", tags=["workflows"])


@router.get("")
def list_workflows(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (db.query(Workflow).filter_by(org_id=user.org_id)
             .order_by(Workflow.name).all())
    return [{"id": w.id, "key": w.key, "name": w.name, "description": w.description,
             "n8n_workflow_id": w.n8n_workflow_id, "is_active": w.is_active,
             "run_count": w.run_count, "success_count": w.success_count,
             "last_run_at": w.last_run_at} for w in items]


@router.patch("/{workflow_id}")
def toggle_workflow(workflow_id: str, payload: WorkflowToggleIn,
                    user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    wf = db.query(Workflow).filter_by(id=workflow_id, org_id=user.org_id).first()
    if not wf:
        raise HTTPException(404, "Workflow not found")
    wf.is_active = payload.is_active
    db.add(AuditLog(org_id=user.org_id, actor=user.email, action="workflow.toggled",
                    entity="workflow", entity_id=workflow_id, meta={"active": payload.is_active}))
    db.commit()
    return {"id": wf.id, "is_active": wf.is_active}


@router.post("/{workflow_id}/test-run")
async def test_run(workflow_id: str, user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    wf = db.query(Workflow).filter_by(id=workflow_id, org_id=user.org_id).first()
    if not wf:
        raise HTTPException(404, "Workflow not found")

    result = {"mode": "local-dry-run", "steps": []}
    settings = get_settings()
    if wf.n8n_workflow_id and settings.n8n_base_url and settings.n8n_api_key:
        import httpx
        try:
            async with httpx.AsyncClient(timeout=30) as client:
                r = await client.post(
                    f"{settings.n8n_base_url}/api/v1/executions",
                    headers={"X-N8N-API-KEY": settings.n8n_api_key},
                    json={"workflowId": wf.n8n_workflow_id, "mode": "manual"})
                result = {"mode": "n8n", "status_code": r.status_code, "body": r.json()}
        except Exception as exc:
            result = {"mode": "n8n-error", "error": str(exc)}

    wf.run_count += 1
    if "error" not in result:
        wf.success_count += 1
    wf.last_run_at = dt.datetime.now(dt.timezone.utc)
    db.commit()
    return {"workflow": wf.key, "result": result}


@router.post("/sync-n8n")
def sync_n8n(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Pull n8n workflow ids by matching our workflow keys in n8n names."""
    settings = get_settings()
    if not settings.n8n_base_url or not settings.n8n_api_key:
        return {"synced": 0, "note": "N8N_BASE_URL / N8N_API_KEY not configured - "
                                     "import workflows from mahadev/n8n/workflows manually"}
    import httpx
    try:
        r = httpx.get(f"{settings.n8n_base_url}/api/v1/workflows",
                      headers={"X-N8N-API-KEY": settings.n8n_api_key}, timeout=30)
        r.raise_for_status()
        remote = {w["name"]: w["id"] for w in r.json().get("data", [])}
    except Exception as exc:
        raise HTTPException(502, f"n8n unreachable: {exc}")
    synced = 0
    for wf in db.query(Workflow).filter_by(org_id=user.org_id).all():
        match = remote.get(f"[MAHADEV] {wf.name}") or remote.get(wf.name)
        if match:
            wf.n8n_workflow_id = match
            synced += 1
    db.commit()
    return {"synced": synced}
