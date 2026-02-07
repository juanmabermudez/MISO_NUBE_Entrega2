import uuid


def test_create_offer_success(client):
    payload = {
        "postId": str(uuid.uuid4()),
        "userId": str(uuid.uuid4()),
        "description": "Caja con libros",
        "size": "MEDIUM",
        "fragile": False,
        "offer": 15,
    }
    response = client.post("/offers", json=payload)
    assert response.status_code == 201
    body = response.get_json()
    assert "id" in body
    assert body["userId"] == payload["userId"]
    assert "createdAt" in body


def test_create_offer_missing_fields(client):
    response = client.post("/offers", json={})
    assert response.status_code == 400


def test_create_offer_invalid_size(client):
    payload = {
        "postId": str(uuid.uuid4()),
        "userId": str(uuid.uuid4()),
        "description": "Algo",
        "size": "HUGE",
        "fragile": False,
        "offer": 10,
    }
    response = client.post("/offers", json=payload)
    assert response.status_code == 412
    assert response.get_json() == {"msg": "El tamaño del paquete no es válido"}


def test_create_offer_negative_offer(client):
    payload = {
        "postId": str(uuid.uuid4()),
        "userId": str(uuid.uuid4()),
        "description": "Algo",
        "size": "SMALL",
        "fragile": True,
        "offer": -1,
    }
    response = client.post("/offers", json=payload)
    assert response.status_code == 412
    assert response.get_json() == {"msg": "La oferta no puede ser negativa"}


def test_list_offers_filters(client):
    post_id = str(uuid.uuid4())
    owner_id = str(uuid.uuid4())

    payload_a = {
        "postId": post_id,
        "userId": owner_id,
        "description": "A",
        "size": "SMALL",
        "fragile": False,
        "offer": 5,
    }
    payload_b = {
        "postId": str(uuid.uuid4()),
        "userId": str(uuid.uuid4()),
        "description": "B",
        "size": "LARGE",
        "fragile": True,
        "offer": 25,
    }

    client.post("/offers", json=payload_a)
    client.post("/offers", json=payload_b)

    # sin filtros
    response = client.get("/offers")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) >= 2

    # filtro por post
    response = client.get(f"/offers?post={post_id}")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) >= 1
    assert all(item["postId"] == post_id for item in data)

    # filtro AND por post + owner
    response = client.get(f"/offers?post={post_id}&owner={owner_id}")
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) == 1
    assert data[0]["postId"] == post_id
    assert data[0]["userId"] == owner_id


def test_get_offer_and_delete(client):
    payload = {
        "postId": str(uuid.uuid4()),
        "userId": str(uuid.uuid4()),
        "description": "Caja",
        "size": "MEDIUM",
        "fragile": False,
        "offer": 10,
    }
    created = client.post("/offers", json=payload).get_json()
    offer_id = created["id"]

    response = client.get(f"/offers/{offer_id}")
    assert response.status_code == 200
    assert response.get_json()["id"] == offer_id

    response = client.delete(f"/offers/{offer_id}")
    assert response.status_code == 200
    assert response.get_json() == {"msg": "la oferta fue eliminada"}

    response = client.get(f"/offers/{offer_id}")
    assert response.status_code == 404


def test_count_and_reset(client):
    client.post(
        "/offers",
        json={
            "postId": str(uuid.uuid4()),
            "userId": str(uuid.uuid4()),
            "description": "X",
            "size": "SMALL",
            "fragile": False,
            "offer": 1,
        },
    )

    response = client.get("/offers/count")
    assert response.status_code == 200
    assert response.get_json()["count"] >= 1

    response = client.post("/offers/reset")
    assert response.status_code == 200
    assert response.get_json() == {"msg": "Todos los datos fueron eliminados"}

    response = client.get("/offers/count")
    assert response.get_json()["count"] == 0


def test_ping(client):
    response = client.get("/offers/ping")
    assert response.status_code == 200
    assert response.data.decode() == "pong"


def test_invalid_uuid_in_get(client):
    response = client.get("/offers/not-a-uuid")
    assert response.status_code == 400


def test_invalid_uuid_in_delete(client):
    response = client.delete("/offers/not-a-uuid")
    assert response.status_code == 400


def test_invalid_filter_post(client):
    response = client.get("/offers?post=not-a-uuid")
    assert response.status_code == 400


def test_invalid_filter_owner(client):
    response = client.get("/offers?owner=not-a-uuid")
    assert response.status_code == 400
