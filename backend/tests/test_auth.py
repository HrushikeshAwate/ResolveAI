import uuid

def test_register_user(client):
    email = f"pytest_user_{uuid.uuid4().hex}@resolveai.com"

    response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": "Pytest User",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == email
    assert data["full_name"] == "Pytest User"
    assert data["role"] == "user"
    assert "password_hash" not in data

def test_duplicate_email_rejected(client):
    payload = {
    "email": f"duplicate_{uuid.uuid4().hex}@resolveai.com",
    "password": "password123",
    "full_name": "Duplicate User",
    }

    first_response = client.post(
        "/auth/register",
        json=payload,
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/auth/register",
        json=payload,
    )

    assert second_response.status_code == 409


def test_login(client):
    email = f"login_test_{uuid.uuid4().hex}@resolveai.com"

    register_response = client.post(
        "/auth/register",
        json={
            "email": email,
            "password": "password123",
            "full_name": "Login Test",
        },
    )

    assert register_response.status_code == 201

    response = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": "password123",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_invalid_password_rejected(client):
    client.post(
        "/auth/register",
        json={
            "email": "wrong_password@resolveai.com",
            "password": "password123",
            "full_name": "Wrong Password",
        },
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "wrong_password@resolveai.com",
            "password": "wrongpassword",
        },
    )

    assert response.status_code == 401
def test_me_requires_authentication(client):
    response = client.get("/auth/me")

    assert response.status_code == 401


def test_me_returns_authenticated_user(client):
    client.post(
        "/auth/register",
        json={
            "email": "me_test@resolveai.com",
            "password": "password123",
            "full_name": "Me Test",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "me_test@resolveai.com",
            "password": "password123",
        },
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/me",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["email"] == "me_test@resolveai.com"
    assert data["full_name"] == "Me Test"
    assert data["role"] == "user"


def test_my_organization_requires_authentication(client):
    response = client.get("/auth/my-organization")

    assert response.status_code == 401


def test_my_organization_returns_authenticated_users_organization(client):
    client.post(
        "/auth/register",
        json={
            "email": "org_test@resolveai.com",
            "password": "password123",
            "full_name": "Organization Test",
        },
    )

    login_response = client.post(
        "/auth/login",
        json={
            "email": "org_test@resolveai.com",
            "password": "password123",
        },
    )

    token = login_response.json()["access_token"]

    response = client.get(
        "/auth/my-organization",
        headers={
            "Authorization": f"Bearer {token}",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["name"] == "Organization Test's Organization"
