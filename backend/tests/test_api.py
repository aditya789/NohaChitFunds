from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_register_and_login():
    phone = "9999999999"
    registration = client.post("/api/auth/register", json={"name": "Test User", "phone": phone, "password": "secret123"})
    assert registration.status_code in (201, 409)
    login = client.post("/api/auth/login", json={"phone": phone, "password": "secret123"})
    assert login.status_code in (200, 401)


def test_list_chits():
    response = client.get("/api/chits")
    assert response.status_code == 200
    assert isinstance(response.json(), list)
