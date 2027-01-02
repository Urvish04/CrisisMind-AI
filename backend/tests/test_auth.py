import uuid


def _unique_email():
    return f"pytest_{uuid.uuid4().hex[:8]}@example.com"


def test_register_and_login(client):
    email = _unique_email()
    password = "secret123"

    # Register
    r = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, "full_name": "Pytest User"},
    )
    assert r.status_code == 201, r.text
    assert r.json()["email"] == email

    # Login (OAuth2 form)
    r = client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": password},
    )
    assert r.status_code == 200, r.text
    token = r.json()["access_token"]
    assert token

    # /me with token
    r = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200, r.text
    assert r.json()["email"] == email


def test_register_duplicate_email(client):
    email = _unique_email()
    payload = {"email": email, "password": "secret123", "full_name": "Dup"}

    r1 = client.post("/api/v1/auth/register", json=payload)
    assert r1.status_code == 201

    r2 = client.post("/api/v1/auth/register", json=payload)
    assert r2.status_code == 400


def test_login_wrong_password(client):
    email = _unique_email()
    client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "secret123", "full_name": "X"},
    )
    r = client.post(
        "/api/v1/auth/login",
        data={"username": email, "password": "wrong"},
    )
    assert r.status_code == 401


def test_me_without_token(client):
    r = client.get("/api/v1/auth/me")
    assert r.status_code == 401