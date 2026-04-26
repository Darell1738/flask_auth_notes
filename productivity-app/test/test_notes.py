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


# helpers

def create_user_and_token(client, username="alice", email="alice@example.com"):
    client.post(
        "/signup",
        json={"username": username, "email": email, "password": "secret123"},
    )
    res = client.post("/login", json={"username": username, "password": "secret123"})
    return res.get_json()["access_token"]


def auth_headers(token):
    return {"Authorization": f"Bearer {token}"}


# GET /notes

def test_get_notes_empty(client):
    token = create_user_and_token(client)
    res = client.get("/notes", headers=auth_headers(token))
    assert res.status_code == 200
    data = res.get_json()
    assert data["notes"] == []
    assert data["total"] == 0


def test_get_notes_unauthenticated(client):
    res = client.get("/notes")
    assert res.status_code == 401


def test_get_notes_pagination(client):
    token = create_user_and_token(client)
    headers = auth_headers(token)

    # create 15 notes
    for i in range(15):
        client.post("/notes", json={"title": f"Note {i}", "content": "body"}, headers=headers)

    res = client.get("/notes?page=1&per_page=10", headers=headers)
    data = res.get_json()
    assert res.status_code == 200
    assert len(data["notes"]) == 10
    assert data["total"] == 15
    assert data["pages"] == 2


# POST /notes

def test_create_note(client):
    token = create_user_and_token(client)
    res = client.post(
        "/notes",
        json={"title": "My first note", "content": "Hello world", "category": "idea"},
        headers=auth_headers(token),
    )
    assert res.status_code == 201
    note = res.get_json()["note"]
    assert note["title"] == "My first note"
    assert note["category"] == "idea"


def test_create_note_missing_fields(client):
    token = create_user_and_token(client)
    res = client.post("/notes", json={"title": "No content"}, headers=auth_headers(token))
    assert res.status_code == 400


# PATCH /notes/<id>

def test_update_own_note(client):
    token = create_user_and_token(client)
    headers = auth_headers(token)
    note_id = client.post(
        "/notes", json={"title": "Old", "content": "Old content"}, headers=headers
    ).get_json()["note"]["id"]

    res = client.patch(f"/notes/{note_id}", json={"title": "New"}, headers=headers)
    assert res.status_code == 200
    assert res.get_json()["note"]["title"] == "New"


def test_update_other_users_note(client):
    token_a = create_user_and_token(client, "alice", "alice@test.com")
    token_b = create_user_and_token(client, "bob", "bob@test.com")

    note_id = client.post(
        "/notes",
        json={"title": "Alice's note", "content": "Private"},
        headers=auth_headers(token_a),
    ).get_json()["note"]["id"]

    res = client.patch(
        f"/notes/{note_id}", json={"title": "Hijacked"}, headers=auth_headers(token_b)
    )
    assert res.status_code == 403


# DELETE /notes/<id>

def test_delete_own_note(client):
    token = create_user_and_token(client)
    headers = auth_headers(token)
    note_id = client.post(
        "/notes", json={"title": "To delete", "content": "bye"}, headers=headers
    ).get_json()["note"]["id"]

    res = client.delete(f"/notes/{note_id}", headers=headers)
    assert res.status_code == 200

    # make sure it's actually gone
    res = client.get("/notes", headers=headers)
    assert res.get_json()["total"] == 0


def test_delete_other_users_note(client):
    token_a = create_user_and_token(client, "alice", "alice@test.com")
    token_b = create_user_and_token(client, "bob", "bob@test.com")

    note_id = client.post(
        "/notes",
        json={"title": "Alice's note", "content": "Private"},
        headers=auth_headers(token_a),
    ).get_json()["note"]["id"]

    res = client.delete(f"/notes/{note_id}", headers=auth_headers(token_b))
    assert res.status_code == 403


def test_delete_nonexistent_note(client):
    token = create_user_and_token(client)
    res = client.delete("/notes/9999", headers=auth_headers(token))
    assert res.status_code == 404
