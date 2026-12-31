"""Lead pipeline + AI scoring (local engine, no keys needed)."""
from fastapi.testclient import TestClient


def test_create_lead_scores(client: TestClient, owner_headers):
    r = client.post("/api/leads", headers=owner_headers, json={
        "business_name": "Gupta Clinic", "industry": "clinic", "city": "Delhi",
        "phone": "9876543210", "source": "walk-in",
        "notes": "wants online booking and whatsapp automation"})
    assert r.status_code == 201
    body = r.json()
    assert body["score"] >= 70  # clinic + automation signals
    assert body["ai"]["tier"] in {"hot", "warm", "cold"}


def test_pipeline_endpoint(client: TestClient, owner_headers):
    r = client.get("/api/leads/pipeline", headers=owner_headers)
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_lead_status_transition(client: TestClient, owner_headers):
    created = client.post("/api/leads", headers=owner_headers,
                          json={"business_name": "City Cafe", "industry": "cafe"}).json()
    lead_id = created["id"]
    r = client.patch(f"/api/leads/{lead_id}/status?new_status=qualified", headers=owner_headers)
    assert r.status_code == 200 and r.json()["status"] == "qualified"
    r = client.patch(f"/api/leads/{lead_id}/status?new_status=bogus", headers=owner_headers)
    assert r.status_code == 422
