"""Task board with AI-employee assignments."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import AuditLog, Task, TaskStatus, User
from ..schemas import TaskIn, TaskStatusIn
from ..security import get_current_user

router = APIRouter(prefix="/api/tasks", tags=["tasks"])

VALID = {s.value for s in TaskStatus}


@router.get("")
def list_tasks(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    tasks = (db.query(Task).filter_by(org_id=user.org_id)
             .order_by(Task.created_at.desc()).limit(300).all())
    return [{"id": t.id, "title": t.title, "detail": t.detail, "status": t.status.value,
             "project_id": t.project_id, "assignee_agent_id": t.assignee_agent_id,
             "due_at": t.due_at, "created_at": t.created_at} for t in tasks]


@router.post("", status_code=201)
def create_task(payload: TaskIn, user: User = Depends(get_current_user),
                db: Session = Depends(get_db)):
    task = Task(org_id=user.org_id, **payload.model_dump())
    db.add(task)
    db.add(AuditLog(org_id=user.org_id, actor=user.email, action="task.created",
                    entity="task", entity_id=task.id))
    db.commit()
    return {"id": task.id, "title": task.title}


@router.patch("/{task_id}/status")
def update_status(task_id: str, payload: TaskStatusIn,
                  user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if payload.status not in VALID:
        raise HTTPException(422, f"status must be one of {sorted(VALID)}")
    task = db.query(Task).filter_by(id=task_id, org_id=user.org_id).first()
    if not task:
        raise HTTPException(404, "Task not found")
    task.status = TaskStatus(payload.status)
    db.commit()
    return {"id": task.id, "status": task.status.value}
