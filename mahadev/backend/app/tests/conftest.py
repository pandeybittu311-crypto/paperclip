"""Test harness: isolated in-memory DB per session, seeded agency, auth helper."""
import os

os.environ["DATABASE_URL"] = "sqlite:///./test_mahadev.db"
os.environ["JWT_SECRET"] = "test-secret"
os.environ["RATE_LIMIT_PER_MINUTE"] = "100000"

import pytest
from fastapi.testclient import TestClient

from app.database import SessionLocal
from app.main import app
from app.seed import seed


@pytest.fixture(scope="session", autouse=True)
def _seed():
    db = SessionLocal()
    seed(db)
    db.close()
    yield


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def owner_headers(client):
    r = client.post("/api/auth/login",
                    json={"email": "owner@mahadev.ai", "password": "Mahadev@2026"})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}
