import os
from types import SimpleNamespace
from bson import ObjectId

os.environ.setdefault("MONGODB_URL", "mongodb://localhost:27017")
os.environ.setdefault("JWT_SECRET", "cloudsync-test-secret")

import pytest
from fastapi.testclient import TestClient
from app import main


# Fake MongoDB collection for isolated tests
class FakeCollection:

    def __init__(self):
        self.documents = []

    def insert_one(self, document):
        saved_document = document.copy()
        saved_document["_id"] = ObjectId()

        self.documents.append(saved_document)

        return SimpleNamespace(
            inserted_id=saved_document["_id"]
        )

    def find(self):
        return [document.copy() for document in self.documents]


# Test fixture
@pytest.fixture
def client(monkeypatch):

    fake_orders = FakeCollection()
    fake_events = FakeCollection()

    fake_mongodb = SimpleNamespace(
        admin=SimpleNamespace(
            command=lambda command: {"ok": 1}
        )
    )

    monkeypatch.setattr(
        main,
        "orders_collection",
        fake_orders
    )

    monkeypatch.setattr(
        main,
        "events_collection",
        fake_events
    )

    monkeypatch.setattr(
        main,
        "client",
        fake_mongodb
    )

    with TestClient(main.app) as test_client:
        yield test_client


# Authentication helper
def get_token(client):

    response = client.post(
        "/token",
        data={
            "username": "admin",
            "password": "admin123"
        }
    )

    assert response.status_code == 200

    return response.json()["access_token"]


# TEST 1: Home endpoint
def test_home_endpoint(client):

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "CloudSync Application Running"


# TEST 2: Application health
def test_health_endpoint(client):

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "Healthy"
    assert response.json()["mongodb"] == "Connected"


# TEST 3: Successful login
def test_login_success(client):

    response = client.post(
        "/token",
        data={
            "username": "admin",
            "password": "admin123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


# TEST 4: Invalid login
def test_login_failure(client):

    response = client.post(
        "/token",
        data={
            "username": "admin",
            "password": "wrongpassword"
        }
    )

    assert response.status_code == 401


# TEST 5: Unauthorized order access
def test_orders_without_token(client):

    response = client.get("/orders")

    assert response.status_code == 401


# TEST 6: Create order
def test_create_order(client):

    token = get_token(client)

    response = client.post(
        "/orders",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "customer_name": "Test Customer",
            "product": "CloudSync Product",
            "amount": 1500
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Order saved successfully"
    assert "order_id" in response.json()


# TEST 7: Retrieve orders
def test_get_orders(client):

    token = get_token(client)

    client.post(
        "/orders",
        headers={
            "Authorization": f"Bearer {token}"
        },
        json={
            "customer_name": "Test Customer",
            "product": "Integration Service",
            "amount": 2500
        }
    )

    response = client.get(
        "/orders",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert response.json()["total_orders"] == 1
    assert response.json()["orders"][0]["product"] == "Integration Service"


# TEST 8: MongoDB integration status
def test_mongodb_integration(client):

    response = client.get("/integration/status")

    assert response.status_code == 200
    assert response.json()["application"] == "CloudSync"
    assert response.json()["database"] == "MongoDB Atlas"
    assert response.json()["status"] == "Connected"


# TEST 9: Integration events
def test_integration_events(client):

    token = get_token(client)

    response = client.get(
        "/integration/events",
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert response.status_code == 200
    assert "total_events" in response.json()
    assert "events" in response.json()