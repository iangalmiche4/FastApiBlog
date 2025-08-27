# tests/test_api.py
import os
from uuid import uuid4
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def unique_email():
    return f"tester_{uuid4().hex[:8]}@example.com"

def test_health_of_docs():
    r = client.get("/docs")
    assert r.status_code == 200

def test_create_and_get_user():
    email = unique_email()
    payload = {"name": "Py Test", "email": email}
    r = client.post("/users", json=payload)
    assert r.status_code == 201, r.text
    user = r.json()
    assert user["email"] == email
    uid = user["id"]

    r = client.get(f"/users/{uid}")
    assert r.status_code == 200
    assert r.json()["id"] == uid
    assert isinstance(r.json()["posts"], list)

def test_email_unique_conflict():
    email = unique_email()
    r1 = client.post("/users", json={"name": "Dup", "email": email})
    assert r1.status_code == 201
    r2 = client.post("/users", json={"name": "Dup2", "email": email})
    assert r2.status_code == 409

def test_create_post_publish_and_filter():
    # create user
    email = unique_email()
    ur = client.post("/users", json={"name": "Poster", "email": email})
    uid = ur.json()["id"]

    # create post (unpublished by default)
    pr = client.post(f"/users/{uid}/posts", json={"title": "Hello", "content": "World"})
    assert pr.status_code == 201
    pid = pr.json()["id"]
    assert pr.json()["is_published"] is False

    # publish via PUT
    upr = client.put(f"/posts/{pid}", json={"is_published": True})
    assert upr.status_code == 200
    assert upr.json()["is_published"] is True

    # filter published
    lr = client.get("/posts", params={"limit": 10, "offset": 0, "is_published": True})
    assert lr.status_code == 200
    data = lr.json()
    assert "total" in data and "items" in data
    assert any(item["id"] == pid for item in data["items"])

def test_update_post_owner_and_pagination():
    # create 2 users
    u1 = client.post("/users", json={"name": "A", "email": unique_email()}).json()
    u2 = client.post("/users", json={"name": "B", "email": unique_email()}).json()

    # create several posts for u1
    created_ids = []
    for i in range(7):
        pr = client.post(f"/users/{u1['id']}/posts", json={"title": f"T{i}", "content": "C"})
        created_ids.append(pr.json()["id"])

    # move last post to u2
    pid = created_ids[-1]
    upr = client.put(f"/posts/{pid}", json={"user_id": u2["id"]})
    assert upr.status_code == 200
    assert upr.json()["user_id"] == u2["id"]

    # pagination page1/page2 (limit=5)
    p1 = client.get("/posts", params={"limit": 5, "offset": 0})
    p2 = client.get("/posts", params={"limit": 5, "offset": 5})
    assert p1.status_code == 200 and p2.status_code == 200
    assert len(p1.json()["items"]) <= 5
    assert len(p2.json()["items"]) <= 5

def test_delete_post_and_user():
    # create user+post
    u = client.post("/users", json={"name": "Del", "email": unique_email()}).json()
    p = client.post(f"/users/{u['id']}/posts", json={"title": "DelMe", "content": "X"}).json()
    # delete post
    dr = client.delete(f"/posts/{p['id']}")
    assert dr.status_code == 204
    # delete user
    dur = client.delete(f"/users/{u['id']}")
    assert dur.status_code == 204
