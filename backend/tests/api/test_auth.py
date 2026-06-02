import pytest
from httpx import AsyncClient
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

@pytest.mark.asyncio
async def test_register_success(async_client: AsyncClient):
    """Verifica che un utente possa registrarsi correttamente."""
    response = await async_client.post(
        "/api/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "securepassword123"
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert "id" in data


@pytest.mark.asyncio
async def test_register_duplicate_email(async_client: AsyncClient):
    """Verifica che l'API prevenga registrazioni con email duplicate."""
    # Prima registrazione
    await async_client.post(
        "/api/auth/register",
        json={"email": "duplicate@example.com", "password": "securepassword123"}
    )
    
    # Seconda registrazione con stessa email
    response2 = await async_client.post(
        "/api/auth/register",
        json={"email": "duplicate@example.com", "password": "securepassword123"}
    )
    assert response2.status_code == 400
    assert "esiste già" in response2.json()["detail"]


@pytest.mark.asyncio
async def test_login_success(async_client: AsyncClient, db_session: AsyncSession):
    """Verifica che un utente esistente riceva il token JWT al login."""
    # Registrazione utente
    await async_client.post(
        "/api/auth/register",
        json={"email": "loginuser@example.com", "password": "securepassword123"}
    )
    
    # Attiva l'utente bypassando l'attivazione token
    await db_session.execute(text("UPDATE users SET is_active = true WHERE email = 'loginuser@example.com'"))
    
    # Login
    response = await async_client.post(
        "/api/auth/login",
        data={
            "username": "loginuser@example.com",
            "password": "securepassword123"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "loginuser@example.com"


@pytest.mark.asyncio
async def test_login_invalid_credentials(async_client: AsyncClient):
    """Verifica fallimento con password errata."""
    # Registrazione utente
    await async_client.post(
        "/api/auth/register",
        json={"email": "wrongpass@example.com", "password": "securepassword123"}
    )
    
    # Login con password errata
    response = await async_client.post(
        "/api/auth/login",
        data={
            "username": "wrongpass@example.com",
            "password": "wrongpassword"
        }
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_auth_me_protected_route(async_client: AsyncClient, db_session: AsyncSession):
    """Verifica l'accesso alla route protetta /api/auth/me con e senza token."""
    # Registrazione e Login
    await async_client.post(
        "/api/auth/register",
        json={"email": "me_user@example.com", "password": "securepassword123"}
    )
    await db_session.execute(text("UPDATE users SET is_active = true WHERE email = 'me_user@example.com'"))
    login_response = await async_client.post(
        "/api/auth/login",
        data={"username": "me_user@example.com", "password": "securepassword123"}
    )
    token = login_response.json()["access_token"]
    
    # Chiamata con token (Successo)
    me_response = await async_client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "me_user@example.com"
    
    # Chiamata senza token (Fallimento 401)
    unauth_response = await async_client.get("/api/auth/me")
    assert unauth_response.status_code == 401
