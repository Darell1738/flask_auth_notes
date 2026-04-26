import pytest
from app import create_app
from models import db


class TestConfig:
    SECRET_KEY = "test-secret"
    JWT_SECRET_KEY = "test-jwt-secret"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_BLOCKLIST_ENABLED = True
    JWT_BLOCKLIST_TOKEN_CHECKS = ["access"]
    TESTING = True


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


# helper functions so I don't repeat myself

def register(client, username="alice", email="alice@example.com", password="secret123"):
    return client.post(
        "/signup",
        json={"username": username, "email": email, "password": password},
    )


def login(client, username="alice", password="secret123"):
    return client.post("/login", json={"username": username, "password": password})


# signup tests

def test_signup_success(client):
    res = register(client)
    assert res.status_code == 201
    data = res.get_json()
    assert "access_token" in data
    assert data["user"]["username"] == "alice"


def test_signup_duplicate_username(client):
    register(client)
    res = register(client)
    assert res.status_code == 400
    assert "Username" in res.get_json()["error"]


def test_signup_missing_fields(client):
    res = client.post("/signup", json={"username": "bob"})
    assert res.status_code == 400


def test_signup_short_password(client):
    res = client.post(
        "/signup",
        json={"username": "bob", "email": "bob@example.com", "password": "123"},
    )
    assert res.status_code == 400


# login tests

def test_login_success(client):
    register(client)
    res = login(client)
    assert res.status_code == 200
    assert "access_token" in res.get_json()


def test_login_wrong_password(client):
    register(client)
    res = login(client, password="wrongpassword")
    assert res.status_code == 401


def test_login_unknown_user(client):
    res = login(client, username="nobody")
    assert res.status_code == 401


# /me tests

def test_me_authenticated(client):
    register(client)
    token = login(client).get_json()["access_token"]
    res = client.get("/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert res.get_json()["user"]["username"] == "alice"


def test_me_unauthenticated(client):
    res = client.get("/me")
    assert res.status_code == 401


# logout tests

def test_logout(client):
    register(client)
    token = login(client).get_json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    res = client.delete("/logout", headers=headers)
    assert res.status_code == 200

    # token should be rejected now
    res = client.get("/me", headers=headers)
    assert res.status_code == 401
