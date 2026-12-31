"""Client projects with the 10-step onboarding pipeline."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import AuditLog, Project, ProjectStatus, User
from ..schemas import ProjectIn
from ..security import get_current_user

router = APIRouter(prefix="/api/projects", tags=["projects"])

ONBOARDING_STEPS = [
    "Discover the business", "Audit existing operations",
    "Identify automation opportunities", "Prepare transformation proposal",
    "Select required services", "Develop the solution", "Test with client approval",
    "Deploy the system", "Train the business owner", "Maintenance & monthly optimization",
]


@router.get("/onboarding-steps")
def onboarding_steps():
    return [{"step": i + 1, "name": s} for i, s in enumerate(ONBOARDING_STEPS)]


@router.get("")
def list_projects(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    projects = (db.query(Project).filter_by(org_id=user.org_id)
                .order_by(Project.started_at.desc()).limit(200).all())
    return [{"id": p.id, "name": p.name, "client_org_id": p.client_org_id,
             "package_code": p.package_code, "status": p.status.value,
             "price_inr": p.price_inr, "progress": p.progress,
             "started_at": p.started_at, "delivered_at": p.delivered_at} for p in projects]


@router.post("", status_code=201)
def create_project(payload: ProjectIn, user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    project = Project(org_id=user.org_id, client_org_id=payload.client_org_id,
                      name=payload.name, package_code=payload.package_code,
                      price_inr=payload.price_inr, lead_id=payload.lead_id,
                      progress=0)
    db.add(project)
    db.add(AuditLog(org_id=user.org_id, actor=user.email, action="project.created",
                    entity="project", entity_id=project.id))
    db.commit()
    return {"id": project.id, "name": project.name}


@router.patch("/{project_id}/status")
def update_status(project_id: str, new_status: str, progress: int | None = None,
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    project = db.query(Project).filter_by(id=project_id, org_id=user.org_id).first()
    if not project:
        raise HTTPException(404, "Project not found")
    try:
        project.status = ProjectStatus(new_status)
    except ValueError:
        raise HTTPException(422, f"Invalid status '{new_status}'")
    if progress is not None:
        project.progress = max(0, min(100, progress))
    if project.status == ProjectStatus.delivered:
        from ..models import now
        project.delivered_at = now()
    db.add(AuditLog(org_id=user.org_id, actor=user.email, action="project.status",
                    entity="project", entity_id=project_id, meta={"to": new_status}))
    db.commit()
    return {"id": project.id, "status": project.status.value, "progress": project.progress}
