"""Smoke: health, auth, RBAC, tenancy."""
from fastapi.testclient import TestClient


def test_health(client: TestClient):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_login_bad_password(client: TestClient):
    r = client.post("/api/auth/login",
                    json={"email": "owner@mahadev.ai", "password": "wrong"})
    assert r.status_code == 401


def test_me_requires_token(client: TestClient):
    assert client.get("/api/auth/me").status_code == 401


def test_me_with_token(client: TestClient, owner_headers):
    r = client.get("/api/auth/me", headers=owner_headers)
    assert r.status_code == 200
    assert r.json()["role"] == "owner"


def test_signup_creates_org_and_owner(client: TestClient):
    r = client.post("/api/auth/signup", json={
        "org_name": "Sharma Sweets", "email": "owner@sharmasweets.in",
        "password": "Sweet@12345", "name": "Ramesh", "city": "Delhi"})
    assert r.status_code == 201, r.text
    assert r.json()["role"] == "owner"
    # tenant isolation: new owner cannot see mahadev agents
    r2 = client.get("/api/agents", headers={"Authorization": f"Bearer {r.json()['access_token']}"})
    assert r2.status_code == 200
    assert r2.json() == []
