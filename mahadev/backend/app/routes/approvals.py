"""Human-in-the-loop approval centre: payments, publishing, outbound sends."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Approval, ApprovalStatus, AuditLog, User
from ..schemas import ApprovalDecisionIn, ApprovalIn
from ..security import get_current_user, require_role

router = APIRouter(prefix="/api/approvals", tags=["approvals"])


@router.get("")
def list_approvals(status_filter: str = "pending", user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    q = db.query(Approval).filter_by(org_id=user.org_id)
    if status_filter != "all":
        try:
            q = q.filter(Approval.status == ApprovalStatus(status_filter))
        except ValueError:
            raise HTTPException(422, "Invalid status filter")
    items = q.order_by(Approval.created_at.desc()).limit(200).all()
    return [{"id": a.id, "agent_id": a.agent_id, "action_type": a.action_type,
             "summary": a.summary, "payload": a.payload, "status": a.status.value,
             "decided_by": a.decided_by, "decided_at": a.decided_at,
             "created_at": a.created_at} for a in items]


@router.post("", status_code=201)
def create_approval(payload: ApprovalIn, user: User = Depends(get_current_user),
                    db: Session = Depends(get_db)):
    approval = Approval(org_id=user.org_id, action_type=payload.action_type,
                        summary=payload.summary, payload=payload.payload)
    db.add(approval)
    db.add(AuditLog(org_id=user.org_id, actor=user.email, action="approval.requested",
                    entity="approval", entity_id=approval.id,
                    meta={"action_type": payload.action_type}))
    db.commit()
    return {"id": approval.id, "status": approval.status.value}


@router.post("/{approval_id}/decision")
def decide(approval_id: str, payload: ApprovalDecisionIn,
           user: User = Depends(require_role("manager")), db: Session = Depends(get_db)):
    approval = db.query(Approval).filter_by(id=approval_id, org_id=user.org_id).first()
    if not approval:
        raise HTTPException(404, "Approval not found")
    if approval.status != ApprovalStatus.pending:
        raise HTTPException(409, "Already decided")
    approval.status = (ApprovalStatus.approved if payload.decision == "approved"
                       else ApprovalStatus.rejected)
    approval.decided_by = user.email
    from ..models import now
    approval.decided_at = now()
    db.add(AuditLog(org_id=user.org_id, actor=user.email, action=f"approval.{payload.decision}",
                    entity="approval", entity_id=approval_id))
    db.commit()
    return {"id": approval.id, "status": approval.status.value}
