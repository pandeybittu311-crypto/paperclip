"""Auth: password hashing (PBKDF2, stdlib only), JWT, RBAC deps, rate limiting."""
import datetime as dt
import hashlib
import hmac
import os
import secrets
import time
from collections import defaultdict, deque

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .config import get_settings
from .database import get_db
from .models import Org, Role, User

settings = get_settings()
bearer = HTTPBearer(auto_error=False)

_PBKDF2_ITERATIONS = 120_000


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), _PBKDF2_ITERATIONS)
    return f"pbkdf2${_PBKDF2_ITERATIONS}${salt}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        _, iterations, salt, digest = stored.split("$")
        candidate = hashlib.pbkdf2_hmac(
            "sha256", password.encode(), salt.encode(), int(iterations))
        return hmac.compare_digest(candidate.hex(), digest)
    except (ValueError, TypeError):
        return False


def create_access_token(user: User) -> str:
    payload = {
        "sub": user.id,
        "org": user.org_id,
        "role": user.role.value if isinstance(user.role, Role) else str(user.role),
        "email": user.email,
        "exp": dt.datetime.now(dt.timezone.utc) + dt.timedelta(minutes=settings.jwt_expire_minutes),
        "iss": "mahadev-ai",
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm="HS256")


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, settings.jwt_secret, algorithms=["HS256"], issuer="mahadev-ai")
    except jwt.PyJWTError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, f"Invalid token: {exc}") from exc


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:
    if creds is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")
    payload = decode_token(creds.credentials)
    user = db.get(User, payload.get("sub"))
    if user is None or not user.is_active:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found or inactive")
    return user


ROLE_RANK = {Role.viewer: 0, Role.agent_operator: 1, Role.manager: 1, Role.owner: 2}


def require_role(minimum: Role):
    def dep(user: User = Depends(get_current_user)) -> User:
        if ROLE_RANK.get(Role(user.role), -1) < ROLE_RANK[minimum]:
            raise HTTPException(status.HTTP_403_FORBIDDEN,
                                f"Requires role {minimum.value} or higher")
        return user
    return dep


def org_scoped(user: User) -> str:
    """Tenant key: all queries MUST filter by this org id."""
    return user.org_id


# ------------------------------------------------- in-memory sliding-window limiter
_buckets: dict[str, deque[float]] = defaultdict(deque)


async def rate_limit(request: Request, limit_per_min: int | None = None):
    limit = limit_per_min or settings.rate_limit_per_minute
    key = request.client.host if request.client else "anonymous"
    now_ms = time.monotonic()
    bucket = _buckets[key]
    while bucket and now_ms - bucket[0] > 60:
        bucket.popleft()
    if len(bucket) >= limit:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Rate limit exceeded")
    bucket.append(now_ms)
