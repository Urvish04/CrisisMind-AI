from unittest.mock import patch


def test_ingestion_events_mocked(client):
    fake_events = [
        {
            "title": "Mocked Earthquake",
            "description": "Mocked event",
            "disaster_type": "earthquake",
            "latitude": 10.0,
            "longitude": 20.0,
            "country": "Mockland",
            "event_date": "2027-01-01T00:00:00+00:00",
            "severity_score": 4.0,
            "severity_label": "medium",
            "source_url": "https://example.com/mock-event-unique-1",
            "source_name": "GDACS",
        }
    ]

    with patch(
        "app.api.v1.ingestion.fetch_reliefweb_reports",
        return_value=fake_events,
    ):
        r = client.post("/api/v1/ingestion/events?limit=1")

    assert r.status_code == 200, r.text
    data = r.json()
    assert data["fetched"] == 1
    assert "inserted" in data
    assert "skipped_duplicates" in data


def test_ingestion_usgs_mocked(client):
    fake_events = [
        {
            "title": "Mocked USGS Quake",
            "description": "Mocked USGS",
            "disaster_type": "earthquake",
            "latitude": 11.0,
            "longitude": 21.0,
            "country": "Mockland",
            "event_date": "2027-01-01T00:00:00+00:00",
            "severity_score": 3.0,
            "severity_label": "low",
            "source_url": "https://example.com/mock-usgs-unique-1",
            "source_name": "USGS",
        }
    ]

    with patch(
        "app.api.v1.ingestion.fetch_usgs_earthquakes",
        return_value=fake_events,
    ):
        r = client.post("/api/v1/ingestion/usgs?limit=1")

    assert r.status_code == 200, r.text
    data = r.json()
    assert data["fetched"] == 1


def test_weather_endpoint(client):
    r = client.get(
        "/api/v1/ingestion/weather",
        params={"latitude": 23.0225, "longitude": 72.5714},
    )
    assert r.status_code == 200
    data = r.json()
    assert "temperature_c" in data or "error" in data


def test_freshness_endpoint(client):
    r = client.get("/api/v1/ingestion/freshness")
    assert r.status_code == 200
    assert "sources" in r.json()


def test_logs_endpoint(client):
    r = client.get("/api/v1/ingestion/logs")
    assert r.status_code == 200
    assert "logs" in r.json()