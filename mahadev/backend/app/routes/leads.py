"""Lead pipeline with AI scoring."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import AuditLog, Lead, LeadStatus, User
from ..orchestrator import orchestrator
from ..schemas import LeadIn, LeadScoreOut
from ..security import get_current_user

router = APIRouter(prefix="/api/leads", tags=["leads"])


@router.get("")
def list_leads(status_filter: str | None = None, user: User = Depends(get_current_user),
               db: Session = Depends(get_db)):
    q = db.query(Lead).filter(Lead.org_id == user.org_id)
    if status_filter:
        q = q.filter(Lead.status == status_filter)
    leads = q.order_by(Lead.created_at.desc()).limit(500).all()
    return [{"id": l.id, "business_name": l.business_name, "contact_name": l.contact_name,
             "phone": l.phone, "email": l.email, "city": l.city, "industry": l.industry,
             "source": l.source, "status": l.status.value, "score": l.score,
             "expected_value_inr": l.expected_value_inr, "notes": l.notes,
             "next_followup_at": l.next_followup_at, "created_at": l.created_at}
            for l in leads]


@router.post("", status_code=201)
async def create_lead(payload: LeadIn, user: User = Depends(get_current_user),
                      db: Session = Depends(get_db)):
    lead = Lead(org_id=user.org_id, **payload.model_dump())
    db.add(lead)
    db.flush()
    result = await orchestrator.score_lead(lead)
    lead.score = result["score"]
    db.add(AuditLog(org_id=user.org_id, actor=user.email, action="lead.created",
                    entity="lead", entity_id=lead.id, meta={"score": lead.score}))
    db.commit()
    return {"id": lead.id, "score": lead.score, "ai": result}


@router.post("/{lead_id}/score", response_model=LeadScoreOut)
async def rescore_lead(lead_id: str, user: User = Depends(get_current_user),
                       db: Session = Depends(get_db)):
    lead = db.query(Lead).filter_by(id=lead_id, org_id=user.org_id).first()
    if not lead:
        raise HTTPException(404, "Lead not found")
    result = await orchestrator.score_lead(lead)
    lead.score = result["score"]
    db.add(AuditLog(org_id=user.org_id, actor=user.email, action="lead.rescored",
                    entity="lead", entity_id=lead.id))
    db.commit()
    return result


@router.patch("/{lead_id}/status")
def update_status(lead_id: str, new_status: str, user: User = Depends(get_current_user),
                  db: Session = Depends(get_db)):
    lead = db.query(Lead).filter_by(id=lead_id, org_id=user.org_id).first()
    if not lead:
        raise HTTPException(404, "Lead not found")
    try:
        lead.status = LeadStatus(new_status)
    except ValueError:
        raise HTTPException(422, f"Invalid status '{new_status}'")
    db.add(AuditLog(org_id=user.org_id, actor=user.email, action="lead.status",
                    entity="lead", entity_id=lead_id, meta={"to": new_status}))
    db.commit()
    return {"id": lead.id, "status": lead.status.value}


@router.get("/pipeline")
def pipeline(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (db.query(Lead.status, func.count(Lead.id), func.sum(Lead.expected_value_inr))
            .filter(Lead.org_id == user.org_id).group_by(Lead.status).all())
    return [{"status": s.value if hasattr(s, "value") else s, "count": c, "value_inr": v or 0}
            for (s, c, v) in rows]
