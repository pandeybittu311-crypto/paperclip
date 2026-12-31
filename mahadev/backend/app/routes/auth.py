"""Signup / login / me. First user of an org becomes owner (multi-tenant bootstrap)."""
import re

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import AuditLog, Org, Role, User
from ..schemas import LoginIn, SignupIn, TokenOut, UserOut
from ..security import create_access_token, get_current_user, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/signup", response_model=TokenOut, status_code=201)
def signup(payload: SignupIn, db: Session = Depends(get_db)):
    if db.query(User).filter_by(email=payload.email).count():
        raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")

    base = re.sub(r"[^a-z0-9]+", "-", payload.org_name.lower()).strip("-") or "org"
    slug, n = base, 1
    while db.query(Org).filter_by(slug=slug).count():
        n += 1
        slug = f"{base}-{n}"

    org = Org(name=payload.org_name, slug=slug, city=payload.city)
    db.add(org)
    db.flush()
    user = User(org_id=org.id, email=payload.email, name=payload.name or payload.email,
                password_hash=hash_password(payload.password), role=Role.owner)
    db.add(user)
    db.add(AuditLog(org_id=org.id, actor=payload.email, action="org.created",
                    entity="org", entity_id=org.id))
    db.commit()
    db.refresh(user)
    return TokenOut(access_token=create_access_token(user), org_id=org.id,
                    role=user.role.value, name=user.name)


@router.post("/login", response_model=TokenOut)
def login(payload: LoginIn, db: Session = Depends(get_db)):
    user = db.query(User).filter_by(email=payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    return TokenOut(access_token=create_access_token(user), org_id=user.org_id,
                    role=user.role.value, name=user.name)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user
