"""AI workforce: listing, metrics, supervised runs, governed tools -> approvals."""
from fastapi.testclient import TestClient


def _find_agent(client, headers, key):
    agents = client.get("/api/agents", headers=headers).json()
    return next(a for a in agents if a["key"] == key)


def test_agents_seeded(client: TestClient, owner_headers):
    agents = client.get("/api/agents", headers=owner_headers).json()
    keys = {a["key"] for a in agents}
    assert "ai_receptionist" in keys and "ai_whatsapp" in keys
    assert len(agents) >= 15  # 12 client-facing + internal workforce


def test_agent_run_local_engine(client: TestClient, owner_headers):
    agent = _find_agent(client, owner_headers, "ai_receptionist")
    r = client.post(f"/api/agents/{agent['id']}/run", headers=owner_headers,
                    json={"input_text": "hello"})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] in {"succeeded", "awaiting_approval"}
    assert body["output_text"]


def test_governed_agent_creates_approval(client: TestClient, owner_headers):
    agent = _find_agent(client, owner_headers, "ai_whatsapp")  # has whatsapp_send governed
    r = client.post(f"/api/agents/{agent['id']}/run", headers=owner_headers,
                    json={"input_text": "please send payment reminder to customer on whatsapp"})
    body = r.json()
    assert body["needs_approval"] is True
    approvals = client.get("/api/approvals", headers=owner_headers).json()
    assert any(a["agent_id"] == agent["id"] for a in approvals)


def test_run_requires_active_agent(client: TestClient, owner_headers):
    agent = _find_agent(client, owner_headers, "ai_reporting")
    client.patch(f"/api/agents/{agent['id']}", headers=owner_headers,
                 params={"is_active": False})
    r = client.post(f"/api/agents/{agent['id']}/run", headers=owner_headers,
                    json={"input_text": "weekly report"})
    assert r.status_code == 409
    client.patch(f"/api/agents/{agent['id']}", headers=owner_headers,
                 params={"is_active": True})
