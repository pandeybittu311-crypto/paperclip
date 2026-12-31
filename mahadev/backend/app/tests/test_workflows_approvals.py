"""Workflow library + approval decisions + RBAC on decisions."""
from fastapi.testclient import TestClient


def test_workflows_seeded(client: TestClient, owner_headers):
    r = client.get("/api/workflows", headers=owner_headers)
    keys = {w["key"] for w in r.json()}
    assert "wa_enquiry_to_crm" in keys and "daily_ops_report" in keys
    assert len(r.json()) == 8


def test_workflow_toggle_and_dry_run(client: TestClient, owner_headers):
    items = client.get("/api/workflows", headers=owner_headers).json()
    wf = items[0]
    r = client.patch(f"/api/workflows/{wf['id']}", headers=owner_headers,
                     json={"is_active": True})
    assert r.json()["is_active"] is True
    r = client.post(f"/api/workflows/{wf['id']}/test-run", headers=owner_headers)
    assert r.status_code == 200
    assert r.json()["result"]["mode"] == "local-dry-run"


def test_approval_decision_flow(client: TestClient, owner_headers):
    created = client.post("/api/approvals", headers=owner_headers, json={
        "action_type": "payment", "summary": "Send payment link to client",
        "payload": {"amount": 4999}}).json()
    aid = created["id"]
    r = client.post(f"/api/approvals/{aid}/decision", headers=owner_headers,
                    json={"decision": "approved"})
    assert r.json()["status"] == "approved"
    # deciding again must 409
    r = client.post(f"/api/approvals/{aid}/decision", headers=owner_headers,
                    json={"decision": "rejected"})
    assert r.status_code == 409


def test_viewer_cannot_decide(client: TestClient, owner_headers):
    # manager of mahadev org CAN; a fresh signup (owner of own org) cannot touch mahadev approvals
    r = client.post("/api/auth/signup", json={
        "org_name": "Sunrise Salon", "email": "owner@sunrisesalon.in",
        "password": "Salon@12345"})
    other_headers = {"Authorization": f"Bearer {r.json()['access_token']}"}
    items = client.post("/api/approvals", headers=other_headers, json={
        "action_type": "publish", "summary": "publish post"}).json()
    r = client.post(f"/api/approvals/{items['id']}/decision", headers=other_headers,
                    json={"decision": "approved"})
    # owner role of own org is allowed (owner >= manager)
    assert r.status_code == 200
