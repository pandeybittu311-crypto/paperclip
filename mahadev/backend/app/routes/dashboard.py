"""Agency OS dashboard: revenue, pipeline, agent activity, approvals."""
import datetime as dt

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import (AgentRun, Approval, ApprovalStatus, Invoice, Lead,
                      LeadStatus, Project, ProjectStatus)
from ..schemas import DashboardOut
from ..security import get_current_user

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardOut)
def dashboard(user=Depends(get_current_user), db: Session = Depends(get_db)):
    org = user.org_id
    month_start = dt.datetime.now(dt.timezone.utc).replace(day=1, hour=0, minute=0, second=0)
    today_start = dt.datetime.now(dt.timezone.utc).replace(hour=0, minute=0, second=0)

    revenue = (db.query(func.coalesce(func.sum(Invoice.amount_inr), 0))
               .filter(Invoice.org_id == org, Invoice.status == "paid",
                       Invoice.paid_at >= month_start).scalar())

    mrr = (db.query(func.coalesce(func.sum(Invoice.amount_inr), 0))
           .filter(Invoice.org_id == org, Invoice.status == "paid",
                   Invoice.kind == "monthly").scalar())

    pipeline = (db.query(func.coalesce(func.sum(Lead.expected_value_inr), 0))
                .filter(Lead.org_id == org,
                        Lead.status.in_([LeadStatus.new, LeadStatus.contacted,
                                         LeadStatus.qualified, LeadStatus.proposal])).scalar())

    active_clients = (db.query(Project.client_org_id).filter_by(org_id=org)
                      .filter(Project.status.in_([ProjectStatus.in_progress,
                                                  ProjectStatus.maintenance]))
                      .distinct().count())

    leads_by_status = dict(db.query(Lead.status, func.count(Lead.id))
                           .filter(Lead.org_id == org).group_by(Lead.status).all())
    projects_by_status = dict(db.query(Project.status, func.count(Project.id))
                              .filter(Project.org_id == org).group_by(Project.status).all())
    leads_by_status = {k.value if hasattr(k, "value") else k: v for k, v in leads_by_status.items()}
    projects_by_status = {k.value if hasattr(k, "value") else k: v
                          for k, v in projects_by_status.items()}

    agent_runs_today = (db.query(func.count(AgentRun.id))
                        .filter(AgentRun.org_id == org, AgentRun.created_at >= today_start).scalar())

    pending = (db.query(func.count(Approval.id))
               .filter(Approval.org_id == org,
                       Approval.status == ApprovalStatus.pending).scalar())

    recent = (db.query(Invoice).filter_by(org_id=org)
              .order_by(Invoice.issued_at.desc()).limit(8).all())

    return DashboardOut(
        revenue_this_month_inr=float(revenue or 0),
        pipeline_value_inr=float(pipeline or 0),
        active_clients=active_clients,
        leads_by_status=leads_by_status,
        projects_by_status=projects_by_status,
        agent_runs_today=agent_runs_today,
        pending_approvals=pending,
        mrr_inr=float(mrr or 0),
        recent_invoices=[{"number": i.number, "amount_inr": i.amount_inr,
                          "status": i.status, "issued_at": str(i.issued_at)} for i in recent],
    )
