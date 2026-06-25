from datetime import datetime, timedelta

import pytest
from httpx import AsyncClient
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.main import app
from app.adapters.db_models import DBUser
from app.core.security import verify_password
from app.routers.auth import get_email_adapter_dep


class DummyEmailAdapter:
    async def send_verification_email(
        self, recipient_email: str, verification_token: str
    ) -> None:
        return None

    async def send_claim_quiz_email(
        self, recipient_email: str, claim_token: str
    ) -> None:
        return None

    async def send_password_reset_email(
        self, recipient_email: str, reset_token: str
    ) -> None:
        return None


@pytest.fixture(autouse=True)
def override_email_adapter():
    app.dependency_overrides[get_email_adapter_dep] = lambda: DummyEmailAdapter()
    yield
    app.dependency_overrides.pop(get_email_adapter_dep, None)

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
async def test_forgot_password_neutral_response_existing_and_missing_email(
    async_client: AsyncClient,
):
    """Verifica che il recupero password non riveli se l'account esiste."""
    await async_client.post(
        "/api/auth/register",
        json={"email": "reset-neutral@example.com", "password": "securepassword123"},
    )

    existing_response = await async_client.post(
        "/api/auth/forgot-password",
        json={"email": "reset-neutral@example.com"},
    )
    missing_response = await async_client.post(
        "/api/auth/forgot-password",
        json={"email": "missing-reset@example.com"},
    )

    assert existing_response.status_code == 200
    assert missing_response.status_code == 200
    assert existing_response.json() == missing_response.json()
    assert existing_response.json()["detail"] == "PASSWORD_RESET_EMAIL_SENT_IF_ACCOUNT_EXISTS"


@pytest.mark.asyncio
async def test_forgot_password_email_validation_failure(async_client: AsyncClient):
    """Verifica che email non valide vengano rifiutate."""
    response = await async_client.post(
        "/api/auth/forgot-password",
        json={"email": "not-an-email"},
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_forgot_password_stores_reset_token_for_existing_account(
    async_client: AsyncClient,
    db_session: AsyncSession,
):
    """Verifica che un account esistente riceva token e timestamp reset."""
    email = "reset-token@example.com"
    await async_client.post(
        "/api/auth/register",
        json={"email": email, "password": "securepassword123"},
    )

    response = await async_client.post(
        "/api/auth/forgot-password",
        json={"email": email},
    )

    assert response.status_code == 200
    result = await db_session.execute(select(DBUser).where(DBUser.email == email))
    user = result.scalar_one()
    assert user.password_reset_token
    assert len(user.password_reset_token) >= 16
    assert user.password_reset_expires_at is not None
    assert user.password_reset_requested_at is not None


@pytest.mark.asyncio
async def test_forgot_password_second_request_supersedes_previous_token(
    async_client: AsyncClient,
    db_session: AsyncSession,
):
    """Verifica che il link piu recente renda obsoleto il precedente."""
    email = "reset-newest@example.com"
    await async_client.post(
        "/api/auth/register",
        json={"email": email, "password": "securepassword123"},
    )

    await async_client.post("/api/auth/forgot-password", json={"email": email})
    result = await db_session.execute(select(DBUser).where(DBUser.email == email))
    first_token = result.scalar_one().password_reset_token

    await async_client.post("/api/auth/forgot-password", json={"email": email})
    result = await db_session.execute(select(DBUser).where(DBUser.email == email))
    second_token = result.scalar_one().password_reset_token

    assert first_token
    assert second_token
    assert second_token != first_token


@pytest.mark.asyncio
async def test_reset_password_updates_password_and_burns_token(
    async_client: AsyncClient,
    db_session: AsyncSession,
):
    """Verifica reset riuscito, cambio password e token monouso."""
    email = "reset-success@example.com"
    await async_client.post(
        "/api/auth/register",
        json={"email": email, "password": "securepassword123"},
    )
    await db_session.execute(text(f"UPDATE users SET is_active = true WHERE email = '{email}'"))
    await async_client.post("/api/auth/forgot-password", json={"email": email})
    result = await db_session.execute(select(DBUser).where(DBUser.email == email))
    token = result.scalar_one().password_reset_token

    response = await async_client.post(
        "/api/auth/reset-password",
        json={"token": token, "password": "newsecurepassword123"},
    )

    assert response.status_code == 200
    result = await db_session.execute(select(DBUser).where(DBUser.email == email))
    user = result.scalar_one()
    assert user.password_reset_token is None
    assert user.password_reset_expires_at is None
    assert verify_password("newsecurepassword123", user.hashed_password)

    login_response = await async_client.post(
        "/api/auth/login",
        data={"username": email, "password": "newsecurepassword123"},
    )
    assert login_response.status_code == 200


@pytest.mark.asyncio
async def test_reset_password_reactivates_inactive_account(
    async_client: AsyncClient,
    db_session: AsyncSession,
):
    """Verifica che il reset riattivi un account inattivo."""
    email = "reset-reactivate@example.com"
    await async_client.post(
        "/api/auth/register",
        json={"email": email, "password": "securepassword123"},
    )
    await async_client.post("/api/auth/forgot-password", json={"email": email})
    result = await db_session.execute(select(DBUser).where(DBUser.email == email))
    token = result.scalar_one().password_reset_token

    response = await async_client.post(
        "/api/auth/reset-password",
        json={"token": token, "password": "newsecurepassword123"},
    )

    assert response.status_code == 200
    result = await db_session.execute(select(DBUser).where(DBUser.email == email))
    assert result.scalar_one().is_active is True


@pytest.mark.asyncio
async def test_reset_password_rejects_invalid_reused_expired_and_superseded_tokens(
    async_client: AsyncClient,
    db_session: AsyncSession,
):
    """Verifica token invalidi, riusati, scaduti e superati."""
    email = "reset-invalid@example.com"
    await async_client.post(
        "/api/auth/register",
        json={"email": email, "password": "securepassword123"},
    )
    await async_client.post("/api/auth/forgot-password", json={"email": email})
    result = await db_session.execute(select(DBUser).where(DBUser.email == email))
    first_token = result.scalar_one().password_reset_token

    invalid_response = await async_client.post(
        "/api/auth/reset-password",
        json={"token": "invalid-token-value", "password": "newsecurepassword123"},
    )
    assert invalid_response.status_code == 400

    await async_client.post("/api/auth/forgot-password", json={"email": email})
    result = await db_session.execute(select(DBUser).where(DBUser.email == email))
    second_token = result.scalar_one().password_reset_token

    superseded_response = await async_client.post(
        "/api/auth/reset-password",
        json={"token": first_token, "password": "newsecurepassword123"},
    )
    assert superseded_response.status_code == 400

    expired_token = "expired-reset-token-value"
    result = await db_session.execute(select(DBUser).where(DBUser.email == email))
    expired_user = result.scalar_one()
    expired_user.password_reset_token = expired_token
    expired_user.password_reset_expires_at = datetime.utcnow() - timedelta(hours=1)
    await db_session.flush()
    expired_response = await async_client.post(
        "/api/auth/reset-password",
        json={"token": expired_token, "password": "newsecurepassword123"},
    )
    assert expired_response.status_code == 400

    await async_client.post("/api/auth/forgot-password", json={"email": email})
    result = await db_session.execute(select(DBUser).where(DBUser.email == email))
    reusable_token = result.scalar_one().password_reset_token
    success_response = await async_client.post(
        "/api/auth/reset-password",
        json={"token": reusable_token, "password": "newsecurepassword123"},
    )
    assert success_response.status_code == 200
    reused_response = await async_client.post(
        "/api/auth/reset-password",
        json={"token": reusable_token, "password": "anotherpassword123"},
    )
    assert reused_response.status_code == 400
    assert second_token != first_token


@pytest.mark.asyncio
async def test_reset_password_password_minimum_validation(
    async_client: AsyncClient,
):
    """Verifica validazione lunghezza minima password reset."""
    response = await async_client.post(
        "/api/auth/reset-password",
        json={"token": "valid-length-token-value", "password": "short"},
    )

    assert response.status_code == 422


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
