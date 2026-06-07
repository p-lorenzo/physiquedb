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
    assert "ERR_USER_EXISTS" in response2.json()["detail"]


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


@pytest.mark.asyncio
async def test_get_my_history(async_client: AsyncClient, db_session: AsyncSession):
    """Verifica il recupero dello storico stime dell'utente autenticato."""
    # 1. Registrazione e attivazione utente
    email = "history_user@example.com"
    await async_client.post(
        "/api/auth/register",
        json={"email": email, "password": "securepassword123"}
    )
    await db_session.execute(text(f"UPDATE users SET is_active = true WHERE email = '{email}'"))
    await db_session.commit()
    
    # Login per ottenere il token
    login_response = await async_client.post(
        "/api/auth/login",
        data={"username": email, "password": "securepassword123"}
    )
    token = login_response.json()["access_token"]
    user_id = login_response.json()["user"]["id"]
    
    # 2. Creazione record fittizi nel DB
    import uuid
    from app.adapters.db_models import DBImage, DBBfEstimate
    from app.domain.models import EstimateSource, Gender, MuscleTier
    
    image_uuid = uuid.UUID("d3b07384-d113-4e4e-862d-0b73059ef8c8")
    user_uuid = uuid.UUID(user_id) if isinstance(user_id, str) else user_id

    image = DBImage(
        id=image_uuid,
        user_id=user_uuid,
        storage_key="test/key.jpg",
        age=25,
        gender=Gender.MALE,
        muscle_tier=MuscleTier.INTERMEDIATE,
        height=180.0,
        weight=80.0
    )
    db_session.add(image)
    await db_session.flush()
    
    estimate = DBBfEstimate(
        image_id=image.id,
        user_id=user_uuid,
        bf_value=12.5,
        source=EstimateSource.QUIZ
    )
    db_session.add(estimate)
    await db_session.commit()
    
    # 3. Chiamata all'endpoint di storico
    response = await async_client.get(
        "/api/auth/me/history",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["bf_value"] == 12.5
    assert "image_url" in data[0]

