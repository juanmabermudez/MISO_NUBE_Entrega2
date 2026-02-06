import uuid
from datetime import datetime, timedelta


def iso(dt: datetime) -> str:
    return dt.replace(microsecond=0).isoformat()


def test_create_post_success(client):
    payload = {
        "routeId": str(uuid.uuid4()),
        "userId": str(uuid.uuid4()),
        "expireAt": iso(datetime.utcnow() + timedelta(hours=1)),
    }
    response = client.post("/posts", json=payload)
    assert response.status_code == 201
    body = response.get_json()
    assert "id" in body
    assert body["userId"] == payload["userId"]
    assert "createdAt" in body


def test_create_post_missing_fields(client):
    response = client.post("/posts", json={})
    assert response.status_code == 400


def test_create_post_invalid_expire(client):
    payload = {
        "routeId": str(uuid.uuid4()),
        "userId": str(uuid.uuid4()),
        "expireAt": iso(datetime.utcnow() - timedelta(hours=1)),
    }
    response = client.post("/posts", json=payload)
    assert response.status_code == 412
    assert response.get_json() == {"msg": "La fecha expiración no es válida"}


def test_list_posts_filters(client):
    route_id = str(uuid.uuid4())
    owner_id = str(uuid.uuid4())
    payload_active = {
        "routeId": route_id,
        "userId": owner_id,
        "expireAt": iso(datetime.utcnow() + timedelta(hours=2)),
    }
    payload_expired = {
        "routeId": str(uuid.uuid4()),
        "userId": str(uuid.uuid4()),
        "expireAt": iso(datetime.utcnow() - timedelta(hours=2)),
    }
    client.post("/posts", json=payload_active)
    client.post("/posts", json=payload_expired)

    response = client.get("/posts?expire=false")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) >= 1
    assert any(item["routeId"] == route_id for item in data)

    response = client.get(f"/posts?route={route_id}&owner={owner_id}")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]["routeId"] == route_id


def test_get_post_and_delete(client):
    payload = {
        "routeId": str(uuid.uuid4()),
        "userId": str(uuid.uuid4()),
        "expireAt": iso(datetime.utcnow() + timedelta(hours=1)),
    }
    created = client.post("/posts", json=payload).get_json()
    post_id = created["id"]

    response = client.get(f"/posts/{post_id}")
    assert response.status_code == 200
    assert response.get_json()["id"] == post_id

    response = client.delete(f"/posts/{post_id}")
    assert response.status_code == 200
    assert response.get_json() == {"msg": "la publicación fue eliminada"}

    response = client.get(f"/posts/{post_id}")
    assert response.status_code == 404


def test_count_and_reset(client):
    client.post(
        "/posts",
        json={
            "routeId": str(uuid.uuid4()),
            "userId": str(uuid.uuid4()),
            "expireAt": iso(datetime.utcnow() + timedelta(hours=1)),
        },
    )
    response = client.get("/posts/count")
    assert response.status_code == 200
    assert response.get_json()["count"] >= 1

    response = client.post("/posts/reset")
    assert response.status_code == 200
    assert response.get_json() == {"msg": "Todos los datos fueron eliminados"}

    response = client.get("/posts/count")
    assert response.get_json()["count"] == 0


def test_ping(client):
    response = client.get("/posts/ping")
    assert response.status_code == 200
    assert response.data.decode() == "pong"


def test_invalid_uuid_in_get(client):
    response = client.get("/posts/not-a-uuid")
    assert response.status_code == 400


def test_invalid_uuid_in_delete(client):
    response = client.delete("/posts/not-a-uuid")
    assert response.status_code == 400


def test_invalid_filter(client):
    response = client.get("/posts?expire=invalid")
    assert response.status_code == 400
