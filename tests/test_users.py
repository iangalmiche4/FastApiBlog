import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_list_users():
    r = client.get("/users")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) >= 3

from uuid import uuid4

def test_create_user_conflict_email():
    email = f"dup_{uuid4().hex[:8]}@example.com"
    r1 = client.post("/users", json={"name": "Dup One", "email": email})
    assert r1.status_code == 201, r1.text
    r2 = client.post("/users", json={"name": "Dup Two", "email": email})
    assert r2.status_code == 409, r2.text


def test_create_get_update_delete_user():
    # create
    payload = {"name": "Zed", "email": "zed@example.com"}
    r = client.post("/users", json=payload)
    assert r.status_code == 201
    user = r.json()
    uid = user["id"]

    # get
    r = client.get(f"/users/{uid}")
    assert r.status_code == 200
    assert r.json()["email"] == "zed@example.com"

    # update
    r = client.put(f"/users/{uid}", json={"name": "Zed Updated"})
    assert r.status_code == 200
    assert r.json()["name"] == "Zed Updated"

    # delete
    r = client.delete(f"/users/{uid}")
    assert r.status_code == 204

    # get again -> 404
    r = client.get(f"/users/{uid}")
    assert r.status_code == 404
