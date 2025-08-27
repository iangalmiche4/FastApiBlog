import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_list_posts():
    r = client.get("/posts", params={"limit": 5, "offset": 0})
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, dict)
    for key in ("total", "limit", "offset", "items"):
        assert key in data
    assert isinstance(data["items"], list)
    assert data["limit"] == 5
    assert data["offset"] == 0
    assert len(data["items"]) <= data["limit"]
    if data["items"]:
        item = data["items"][0]
        for k in ("id", "user_id", "title", "content", "is_published", "created_at"):
            assert k in item


def test_create_get_update_delete_post():
    # create for user 1
    payload = {"title": "New Post", "content": "content"}
    r = client.post("/users/1/posts", json=payload)
    assert r.status_code == 201
    post = r.json()
    pid = post["id"]

    # get
    r = client.get(f"/posts/{pid}")
    assert r.status_code == 200

    # update
    r = client.put(f"/posts/{pid}", json={"title": "Edited"})
    assert r.status_code == 200
    assert r.json()["title"] == "Edited"

    # delete
    r = client.delete(f"/posts/{pid}")
    assert r.status_code == 204

    # get again -> 404
    r = client.get(f"/posts/{pid}")
    assert r.status_code == 404
