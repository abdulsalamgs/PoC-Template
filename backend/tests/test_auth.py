import pytest

from tests.conftest import auth_headers


@pytest.mark.asyncio
async def test_login_wrong_password(client, admin_user):
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "admin@test.com", "password": "wrongpassword"},
    )
    assert resp.status_code == 401
    assert resp.json()["detail"] == "Invalid credentials"


@pytest.mark.asyncio
async def test_login_nonexistent_email(client):
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "nobody@test.com", "password": "somepassword"},
    )
    assert resp.status_code == 401
    assert resp.json()["detail"] == "Invalid credentials"


@pytest.mark.asyncio
async def test_password_claim_flow(client, admin_token):
    # Admin creates unclaimed user
    resp = await client.post(
        "/api/v1/admin/users",
        json={"email": "alice@claim.com", "full_name": "Alice"},
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 201
    assert resp.json()["password_set"] is False

    # Alice claims her password on first login
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "alice@claim.com", "password": "alicepw1"},
    )
    assert resp.status_code == 200
    token = resp.json()["access_token"]

    # /auth/me shows password_set=true
    resp = await client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 200
    assert resp.json()["password_set"] is True


@pytest.mark.asyncio
async def test_claim_short_password(client, admin_token):
    resp = await client.post(
        "/api/v1/admin/users",
        json={"email": "shortpw@claim.com"},
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 201

    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "shortpw@claim.com", "password": "short"},
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_second_login_wrong_password_after_claim(client, admin_token):
    resp = await client.post(
        "/api/v1/admin/users",
        json={"email": "bob@claim.com"},
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 201

    # Claim
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "bob@claim.com", "password": "bobpassword1"},
    )
    assert resp.status_code == 200

    # Wrong password should be rejected
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "bob@claim.com", "password": "wrongpassword99"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_change_password(client, admin_token):
    # Create and claim a user
    resp = await client.post(
        "/api/v1/admin/users",
        json={"email": "changepw@test.com"},
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 201
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "changepw@test.com", "password": "oldpassword1"},
    )
    assert resp.status_code == 200
    token = resp.json()["access_token"]

    # Change password
    resp = await client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "oldpassword1", "new_password": "newpassword1"},
        headers=auth_headers(token),
    )
    assert resp.status_code == 204

    # Old password rejected
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "changepw@test.com", "password": "oldpassword1"},
    )
    assert resp.status_code == 401

    # New password works
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "changepw@test.com", "password": "newpassword1"},
    )
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_change_password_wrong_current(client, admin_user, admin_token):
    resp = await client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "wrongcurrent", "new_password": "newpassword1"},
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_change_password_too_short(client, admin_user, admin_token):
    resp = await client.post(
        "/api/v1/auth/change-password",
        json={"current_password": "adminpw1", "new_password": "short"},
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_email_case_folding(client, admin_token):
    resp = await client.post(
        "/api/v1/admin/users",
        json={"email": "Foo@X.com"},
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 201

    # Login with lowercased email
    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "foo@x.com", "password": "fooxpassword"},
    )
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_duplicate_email_different_case(client, admin_token):
    resp = await client.post(
        "/api/v1/admin/users",
        json={"email": "dupcase@test.com"},
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 201

    resp = await client.post(
        "/api/v1/admin/users",
        json={"email": "DUPCASE@test.com"},
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_me_invalid_token(client):
    resp = await client.get("/api/v1/auth/me", headers={"Authorization": "Bearer invalidtoken"})
    assert resp.status_code == 401
    assert resp.headers.get("www-authenticate") == "Bearer"


@pytest.mark.asyncio
async def test_me_deleted_user(client, admin_token):
    # Create a user, claim password, then delete
    resp = await client.post(
        "/api/v1/admin/users",
        json={"email": "todelete@test.com"},
        headers=auth_headers(admin_token),
    )
    user_id = resp.json()["id"]

    resp = await client.post(
        "/api/v1/auth/login",
        data={"username": "todelete@test.com", "password": "deletepassword"},
    )
    token = resp.json()["access_token"]

    # Delete the user
    resp = await client.delete(
        f"/api/v1/admin/users/{user_id}",
        headers=auth_headers(admin_token),
    )
    assert resp.status_code == 204

    # Old token should now return 401
    resp = await client.get("/api/v1/auth/me", headers=auth_headers(token))
    assert resp.status_code == 401
