"""Conversational memory + dashboard aggregates."""
from fastapi.testclient import TestClient


def test_conversation_flow(client: TestClient, owner_headers):
    agents = client.get("/api/agents", headers=owner_headers).json()
    receptionist = next(a for a in agents if a["key"] == "ai_receptionist")
    convo = client.post("/api/chat/conversations", headers=owner_headers,
                        params={"agent_id": receptionist["id"]}).json()
    r = client.post(f"/api/chat/conversations/{convo['id']}/messages", headers=owner_headers,
                    json={"message": "namaste, price kitna hai?"})
    assert r.status_code == 200
    assert "₹" in r.json()["content"] or "package" in r.json()["content"].lower()
    # memory: conversation now has 2 messages
    detail = client.get(f"/api/chat/conversations/{convo['id']}", headers=owner_headers).json()
    assert len(detail["messages"]) == 2


def test_dashboard_aggregates(client: TestClient, owner_headers):
    r = client.get("/api/dashboard", headers=owner_headers)
    assert r.status_code == 200
    body = r.json()
    for key in ("revenue_this_month_inr", "pipeline_value_inr", "mrr_inr",
                "leads_by_status", "projects_by_status", "agent_runs_today",
                "pending_approvals"):
        assert key in body
