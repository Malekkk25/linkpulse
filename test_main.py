from fastapi.testclient import TestClient

from main import app

client = TestClient(app)  # calls the API without starting a server


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_safe_link():
    response = client.post("/check", json={"url": "https://google.com"})
    assert response.json()["verdict"] == "LOW RISK"


def test_dangerous_link():
    link = {"url": "http://192.168.1.1/login-verify"}
    response = client.post("/check", json=link)
    assert response.json()["verdict"] == "DANGEROUS"
    assert response.json()["score"] == "70/100"


def test_missing_url():
    response = client.post("/check", json={})
    assert response.status_code == 422  # request refused


def test_stats():
    client.post("/check", json={"url": "https://example.com"})
    response = client.get("/stats")
    assert response.json()["recent"][0]["url"] == "https://example.com"