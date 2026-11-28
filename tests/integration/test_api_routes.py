import pytest


def register_user(client, username="testuser", email="test@example.com"):
    return client.post(
        "/users/register",
        json={
            "first_name": "Test",
            "last_name": "User",
            "email": email,
            "username": username,
            "password": "SecurePass123"
        }
    )


def login_user(client, username="testuser"):
    return client.post(
        "/users/login",
        json={
            "username": username,
            "password": "SecurePass123"
        }
    )


def get_auth_headers(client):
    register_response = register_user(client)
    assert register_response.status_code == 201

    login_response = login_user(client)
    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def test_user_registration(client):
    response = register_user(client)

    assert response.status_code == 201
    assert response.json()["username"] == "testuser"
    assert response.json()["email"] == "test@example.com"
    assert "password" not in response.json()


def test_duplicate_user_registration(client):
    register_user(client)

    response = register_user(client)

    assert response.status_code == 400


def test_user_login(client):
    register_user(client)

    response = login_user(client)

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"
    assert response.json()["user"]["username"] == "testuser"


def test_invalid_login(client):
    response = login_user(client)

    assert response.status_code == 401


def test_create_calculation(client):
    headers = get_auth_headers(client)

    response = client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "add"},
        headers=headers
    )

    assert response.status_code == 201
    assert response.json()["a"] == 10
    assert response.json()["b"] == 5
    assert response.json()["type"] == "add"
    assert response.json()["result"] == 15


def test_list_calculations(client):
    headers = get_auth_headers(client)

    client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "add"},
        headers=headers
    )

    response = client.get("/calculations/", headers=headers)

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["result"] == 15


def test_get_calculation(client):
    headers = get_auth_headers(client)

    create_response = client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "multiply"},
        headers=headers
    )

    calculation_id = create_response.json()["id"]

    response = client.get(
        f"/calculations/{calculation_id}",
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["result"] == 50


def test_update_calculation(client):
    headers = get_auth_headers(client)

    create_response = client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "add"},
        headers=headers
    )

    calculation_id = create_response.json()["id"]

    response = client.put(
        f"/calculations/{calculation_id}",
        json={"a": 20, "b": 5, "type": "multiply"},
        headers=headers
    )

    assert response.status_code == 200
    assert response.json()["a"] == 20
    assert response.json()["type"] == "multiply"
    assert response.json()["result"] == 100


def test_delete_calculation(client):
    headers = get_auth_headers(client)

    create_response = client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "add"},
        headers=headers
    )

    calculation_id = create_response.json()["id"]

    delete_response = client.delete(
        f"/calculations/{calculation_id}",
        headers=headers
    )

    assert delete_response.status_code == 204

    get_response = client.get(
        f"/calculations/{calculation_id}",
        headers=headers
    )

    assert get_response.status_code == 404


def test_calculation_requires_authentication(client):
    response = client.get("/calculations/")

    assert response.status_code == 401


def test_division_by_zero_rejected(client):
    headers = get_auth_headers(client)

    response = client.post(
        "/calculations/",
        json={"a": 10, "b": 0, "type": "divide"},
        headers=headers
    )

    assert response.status_code == 400


def test_user_cannot_access_another_users_calculation(client):
    first_headers = get_auth_headers(client)

    create_response = client.post(
        "/calculations/",
        json={"a": 10, "b": 5, "type": "add"},
        headers=first_headers
    )

    calculation_id = create_response.json()["id"]

    register_response = register_user(
        client,
        username="seconduser",
        email="second@example.com"
    )
    assert register_response.status_code == 201

    second_login = login_user(client, username="seconduser")
    second_headers = {
        "Authorization": f"Bearer {second_login.json()['access_token']}"
    }

    response = client.get(
        f"/calculations/{calculation_id}",
        headers=second_headers
    )

    assert response.status_code == 404