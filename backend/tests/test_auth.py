from tests.conftest import auth_headers, register_user_token


def test_register_and_login_flow(client):
    token, user = register_user_token(client, "Alice Admin", "alice@appzeon.dev", "admin")
    assert user["email"] == "alice@appzeon.dev"
    assert user["role"] == "admin"

    # Duplicate email fails with 409
    dup = client.post(
        "/api/v1/auth/register",
        json={"name": "Alice 2", "email": "alice@appzeon.dev", "password": "Secret123!", "role": "developer"},
    )
    assert dup.status_code == 409

    # Login succeeds
    login = client.post("/api/v1/auth/login", json={"email": "alice@appzeon.dev", "password": "Secret123!"})
    assert login.status_code == 200
    assert "access_token" in login.json()

    # /auth/me returns profile
    me = client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert me.status_code == 200
    assert me.json()["email"] == "alice@appzeon.dev"


def test_invalid_login_and_unauthenticated_access(client):
    register_user_token(client, "Dev One", "dev1@appzeon.dev", "developer")

    bad_login = client.post("/api/v1/auth/login", json={"email": "dev1@appzeon.dev", "password": "WrongPassword"})
    assert bad_login.status_code == 401

    no_token = client.get("/api/v1/auth/me")
    assert no_token.status_code == 401
