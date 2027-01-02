def test_unknown_route_404(client):
    r = client.get("/api/v1/does-not-exist")
    assert r.status_code == 404


def test_method_not_allowed(client):
    # DELETE on a GET-only endpoint
    r = client.delete("/health")
    assert r.status_code == 405


def test_invalid_json_body(client):
    r = client.post(
        "/api/v1/auth/register",
        data="not-json",
        headers={"Content-Type": "application/json"},
    )
    assert r.status_code in (400, 422)


def test_missing_required_fields_register(client):
    r = client.post("/api/v1/auth/register", json={"email": "x@y.com"})
    assert r.status_code == 422