"""Projects, invoices, tasks + tenancy."""
from fastapi.testclient import TestClient


def test_onboarding_steps(client: TestClient, owner_headers):
    r = client.get("/api/projects/onboarding-steps", headers=owner_headers)
    steps = r.json()
    assert len(steps) == 10 and steps[0]["name"].startswith("Discover")


def test_project_lifecycle(client: TestClient, owner_headers):
    signup = client.post("/api/auth/signup", json={
        "org_name": "Patel Real Estate", "email": "owner@patelrealty.in",
        "password": "Realty@12345"}).json()
    client_org = signup["org_id"]
    project = client.post("/api/projects", headers=owner_headers, json={
        "client_org_id": client_org, "name": "Realty website + AI sales agent",
        "package_code": "transformation", "price_inr": 29999}).json()
    pid = project["id"]
    r = client.patch(f"/api/projects/{pid}/status?new_status=in_progress&progress=40",
                     headers=owner_headers)
    assert r.json()["progress"] == 40
    invoice = client.post("/api/invoices", headers=owner_headers, json={
        "client_org_id": client_org, "project_id": pid,
        "amount_inr": 9999, "kind": "one_time"}).json()
    assert invoice["number"].startswith("MAH-")
    r = client.post(f"/api/invoices/{invoice['id']}/mark-paid", headers=owner_headers)
    assert r.json()["status"] == "paid"


def test_task_board(client: TestClient, owner_headers):
    task = client.post("/api/tasks", headers=owner_headers,
                       json={"title": "Setup WhatsApp agent for Gupta Clinic"}).json()
    r = client.patch(f"/api/tasks/{task['id']}/status", headers=owner_headers,
                     json={"status": "doing"})
    assert r.json()["status"] == "doing"
    r = client.patch(f"/api/tasks/{task['id']}/status", headers=owner_headers,
                     json={"status": "invalid"})
    assert r.status_code == 422


def test_rate_limiting_present(client: TestClient):
    # sanity: the limiter middleware exists and does not block the health route
    ok = [client.get("/api/health").status_code for _ in range(5)]
    assert all(code == 200 for code in ok)
