def test_analytics_summary(client):
    r = client.get("/api/v1/analytics/summary")
    assert r.status_code == 200, r.text
    data = r.json()

    assert "total_incidents" in data
    assert "by_category" in data
    assert "by_severity" in data
    assert "recent_incidents" in data
    assert "trends" in data
    assert "freshness" in data

    assert isinstance(data["total_incidents"], int)
    assert isinstance(data["by_category"], list)
    assert isinstance(data["by_severity"], list)
    assert isinstance(data["recent_incidents"], list)
    assert isinstance(data["trends"], list)
    assert isinstance(data["freshness"], list)