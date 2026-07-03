from fastapi.testclient import TestClient

from property_agent.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_chat_requires_api_key(monkeypatch):
    from property_agent import config

    monkeypatch.setattr(config.settings, "groq_api_key", "")
    response = client.post(
        "/chat",
        json={"session_id": "test", "message": "hello"},
    )
    assert response.status_code == 503
