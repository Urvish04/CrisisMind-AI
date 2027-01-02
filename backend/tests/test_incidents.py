import uuid
from datetime import datetime, timezone


def _unique_email():
    return f"pytest_inc_{uuid.uuid4().hex[:8]}@example.com"


def _get_token(client):
    email = _unique_email()
    password = "secret123"
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": "Inc Tester"},
    )
    r = client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": password},
    )
    return r.json()["access_token"]


def test_list_incidents(client):
    r = client.get("/api/v1/incidents")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_create_update_delete_incident(client):
    token = _get_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "title": f"Pytest Flood {uuid.uuid4().hex[:6]}",
        "description": "Flooding from automated test",
        "disaster_type": "flood",
        "latitude": 23.0225,
        "longitude": 72.5714,
        "country": "India",
        "event_date": datetime.now(timezone.utc).isoformat(),
        "severity_score": 6.5,
        "severity_label": "high",
    }

    # Create
    r = client.post("/api/v1/incidents", json=payload, headers=headers)
    assert r.status_code == 201, r.text
    inc = r.json()
    inc_id = inc["id"]

    # Read
    r = client.get(f"/api/v1/incidents/{inc_id}")
    assert r.status_code == 200
    assert r.json()["title"] == payload["title"]

    # Update
    r = client.put(
        f"/api/v1/incidents/{inc_id}",
        json={"severity_score": 8.0, "severity_label": "critical"},
        headers=headers,
    )
    assert r.status_code == 200
    assert r.json()["severity_label"] == "critical"

    # Delete
    r = client.delete(f"/api/v1/incidents/{inc_id}", headers=headers)
    assert r.status_code == 204

    # Confirm gone
    r = client.get(f"/api/v1/incidents/{inc_id}")
    assert r.status_code == 404


def test_incident_filters(client):
    r = client.get(
        "/api/v1/incidents",
        params={"disaster_type": "earthquake", "limit": 5},
    )
    assert r.status_code == 200
    for item in r.json():
        assert item["disaster_type"] == "earthquake"


def test_incident_validation(client):
    token = _get_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    # Invalid latitude (>90) should be 422
    r = client.post(
        "/api/v1/incidents",
        json={
            "title": "Bad latitude",
            "disaster_type": "earthquake",
            "latitude": 999,
            "longitude": 0,
            "event_date": datetime.now(timezone.utc).isoformat(),
        },
        headers=headers,
    )
    assert r.status_code == 422


def test_incident_not_found(client):
    r = client.get("/api/v1/incidents/999999")
    assert r.status_code == 404