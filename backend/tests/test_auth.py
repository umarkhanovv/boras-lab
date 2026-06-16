import pytest
from httpx import AsyncClient

# Assuming the fixtures from conftest provide `async_client` and other needed utilities.

@pytest.mark.anyio
async def test_register_student_success(async_client: AsyncClient):
    response = await async_client.post("/auth/register", json={
        "email": "student@example.com",
        "password": "StrongPass123!",
        "role": "student",
        "name": "Student One"
    })
    assert response.status_code == 201
    data = response.json()
    assert data.get("id")
    assert data.get("email") == "student@example.com"

@pytest.mark.anyio
async def test_register_owner_success(async_client: AsyncClient):
    response = await async_client.post("/auth/register", json={
        "email": "owner@example.com",
        "password": "StrongPass123!",
        "role": "owner",
        "name": "Owner One"
    })
    assert response.status_code == 201
    data = response.json()
    assert data.get("role") == "owner"

@pytest.mark.anyio
async def test_register_duplicate_email_409(async_client: AsyncClient):
    # First registration
    await async_client.post("/auth/register", json={
        "email": "duplicate@example.com",
        "password": "StrongPass123!",
        "role": "student",
        "name": "First"
    })
    # Duplicate registration
    response = await async_client.post("/auth/register", json={
        "email": "duplicate@example.com",
        "password": "AnotherPass123!",
        "role": "student",
        "name": "Second"
    })
    assert response.status_code == 409

@pytest.mark.anyio
async def test_login_success_returns_tokens(async_client: AsyncClient):
    # Register a user first
    await async_client.post("/auth/register", json={
        "email": "login@example.com",
        "password": "StrongPass123!",
        "role": "student",
        "name": "Login User"
    })
    response = await async_client.post("/auth/login", json={
        "email": "login@example.com",
        "password": "StrongPass123!"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data

@pytest.mark.anyio
async def test_login_wrong_password_401(async_client: AsyncClient):
    # Register a user first
    await async_client.post("/auth/register", json={
        "email": "wrongpw@example.com",
        "password": "StrongPass123!",
        "role": "student",
        "name": "Wrong PW"
    })
    response = await async_client.post("/auth/login", json={
        "email": "wrongpw@example.com",
        "password": "WrongPass!"
    })
    assert response.status_code == 401

@pytest.mark.anyio
async def test_refresh_token_rotation(async_client: AsyncClient):
    # Register and login to get a refresh token
    await async_client.post("/auth/register", json={
        "email": "refresh@example.com",
        "password": "StrongPass123!",
        "role": "student",
        "name": "Refresh User"
    })
    login_resp = await async_client.post("/auth/login", json={
        "email": "refresh@example.com",
        "password": "StrongPass123!"
    })
    refresh_token = login_resp.json()["refresh_token"]
    # Use refresh endpoint
    refresh_resp = await async_client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert refresh_resp.status_code == 200
    new_token = refresh_resp.json()["refresh_token"]
    assert new_token != refresh_token

@pytest.mark.anyio
async def test_logout_invalidates_refresh_token(async_client: AsyncClient):
    # Register and login
    await async_client.post("/auth/register", json={
        "email": "logout@example.com",
        "password": "StrongPass123!",
        "role": "student",
        "name": "Logout User"
    })
    login_resp = await async_client.post("/auth/login", json={
        "email": "logout@example.com",
        "password": "StrongPass123!"
    })
    refresh_token = login_resp.json()["refresh_token"]
    # Logout
    logout_resp = await async_client.post("/auth/logout", json={"refresh_token": refresh_token})
    assert logout_resp.status_code == 200
    # Attempt to refresh with same token should fail
    refresh_again = await async_client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert refresh_again.status_code == 401

@pytest.mark.anyio
async def test_me_requires_auth(async_client: AsyncClient):
    # Directly call /auth/me without token
    resp = await async_client.get("/auth/me")
    assert resp.status_code == 401
