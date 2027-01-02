def test_ai_chat_endpoint(client):
    r = client.post(
        "/api/v1/ai/chat",
        json={"question": "What are the latest earthquakes?", "limit": 3},
    )
    assert r.status_code == 200, r.text
    data = r.json()
    assert "answer" in data
    assert "citations" in data
    assert isinstance(data["citations"], list)


def test_ai_chat_empty_question(client):
    r = client.post("/api/v1/ai/chat", json={"question": "", "limit": 3})
    assert r.status_code == 422


def test_duplicates_endpoint(client):
    r = client.get("/api/v1/ai/duplicates/1")
    assert r.status_code in (200, 404)
    if r.status_code == 200:
        data = r.json()
        assert "potential_duplicates" in data
        assert isinstance(data["potential_duplicates"], list)