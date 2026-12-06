"""Integration tests for the Flask web application."""

import pytest
from app import app


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("BASE_RATE", "150")
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


@pytest.fixture
def valid_form():
    return {
        "name": "Test Customer",
        "email": "test@example.com",
        "phone": "0400000000",
        "location": "Gold Coast",
        "service": "Polishing",
        "surface": "Marble",
        "condition": "Damaged",
        "finish": "Polished",
        "damage": "yes",
        "photos": "yes",
        "area": "50",
    }


def test_homepage(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Smart Quote Request Assistant" in response.data


def test_health_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_health_environment(client, monkeypatch):
    monkeypatch.setenv("APP_ENV", "testing")
    monkeypatch.setenv("APP_VERSION", "2.0.0")

    response = client.get("/health")

    assert response.json["environment"] == "testing"
    assert response.json["version"] == "2.0.0"


def test_successful_quote(client, valid_form):
    response = client.post("/", data=valid_form)

    assert response.status_code == 200
    assert b"Quote Request Summary" in response.data
    assert b"$8,437.50" in response.data
    assert b"$10,312.50" in response.data


def test_invalid_email(client, valid_form):
    valid_form["email"] = "invalid"

    response = client.post("/", data=valid_form)

    assert b"Please enter a valid email address." in response.data


def test_invalid_phone(client, valid_form):
    valid_form["phone"] = "abc"

    response = client.post("/", data=valid_form)

    assert b"Please enter a valid phone number." in response.data


def test_invalid_area(client, valid_form):
    valid_form["area"] = "-10"

    response = client.post("/", data=valid_form)

    assert b"Area must be greater than zero." in response.data


def test_missing_customer_name(client, valid_form):
    valid_form["name"] = ""

    response = client.post("/", data=valid_form)

    assert b"Please complete all required fields." in response.data