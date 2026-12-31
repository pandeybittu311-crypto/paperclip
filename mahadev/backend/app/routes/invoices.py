"""Invoices + revenue records (no real payment capture - compliant drafts/records)."""
import datetime as dt

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import AuditLog, Invoice, User
from ..schemas import InvoiceIn
from ..security import get_current_user, require_role

router = APIRouter(prefix="/api/invoices", tags=["invoices"])


def _next_number(db: Session) -> str:
    year = dt.datetime.now().year
    count = db.query(Invoice).count() + 1
    return f"MAH-{year}-{count:04d}"


@router.get("")
def list_invoices(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (db.query(Invoice).filter_by(org_id=user.org_id)
             .order_by(Invoice.issued_at.desc()).limit(300).all())
    return [{"id": i.id, "number": i.number, "client_org_id": i.client_org_id,
             "project_id": i.project_id, "amount_inr": i.amount_inr, "kind": i.kind,
             "status": i.status, "issued_at": i.issued_at, "paid_at": i.paid_at}
            for i in items]


@router.post("", status_code=201)
def create_invoice(payload: InvoiceIn, user: User = Depends(get_current_user),
                   db: Session = Depends(get_db)):
    invoice = Invoice(org_id=user.org_id, client_org_id=payload.client_org_id,
                      project_id=payload.project_id, amount_inr=payload.amount_inr,
                      kind=payload.kind, number=_next_number(db), status="draft")
    db.add(invoice)
    db.add(AuditLog(org_id=user.org_id, actor=user.email, action="invoice.created",
                    entity="invoice", entity_id=invoice.id,
                    meta={"amount": payload.amount_inr}))
    db.commit()
    return {"id": invoice.id, "number": invoice.number}


@router.post("/{invoice_id}/mark-paid")
def mark_paid(invoice_id: str, user: User = Depends(require_role("manager")),
              db: Session = Depends(get_db)):
    invoice = db.query(Invoice).filter_by(id=invoice_id, org_id=user.org_id).first()
    if not invoice:
        raise HTTPException(404, "Invoice not found")
    invoice.status = "paid"
    invoice.paid_at = dt.datetime.now(dt.timezone.utc)
    db.add(AuditLog(org_id=user.org_id, actor=user.email, action="invoice.paid",
                    entity="invoice", entity_id=invoice_id,
                    meta={"amount": invoice.amount_inr}))
    db.commit()
    return {"id": invoice.id, "status": invoice.status}
