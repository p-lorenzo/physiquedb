import pytest
from app.domain.ports import ImageAnalysisPort
from app.routers.upload import get_vision_adapter
from httpx import AsyncClient


def create_test_image() -> bytes:
    """Helper: crea un piccolo JPEG valido per i test."""
    from io import BytesIO

    from PIL import Image

    buf = BytesIO()
    img = Image.new("RGB", (100, 100), color="blue")
    img.save(buf, "jpeg")
    return buf.getvalue()


class MockVisionAdapter(ImageAnalysisPort):
    async def validate_physique_image(self, file_data: bytes) -> tuple[bool, str]:
        return True, "YES: Test image is valid"


# ── Onboarding ────────────────────────────────────────


@pytest.mark.asyncio
async def test_upload_onboarding_success(async_client: AsyncClient):
    """L'onboarding dell'upload deve validare e restituire l'immagine ottimizzata."""
    from app.main import app

    app.dependency_overrides[get_vision_adapter] = lambda: MockVisionAdapter()

    test_img = create_test_image()
    response = await async_client.post(
        "/api/upload/onboarding",
        data={
            "email": "upload_test@example.com",
            "age": "30",
            "gender": "male",
            "height": "178.0",
            "weight": "82.5",
            "muscle_tier": "advanced",
        },
        files={"image": ("test.jpg", test_img, "image/jpeg")},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "validated"
    assert "optimized_image" in data
    assert data["optimized_image"].startswith("data:image/jpeg;base64,")
    assert data["message"] == "MSG_IMAGE_VALIDATED"

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_upload_onboarding_invalid_data(async_client: AsyncClient):
    """Dati fuori range (es. peso 999) devono essere respinti con 422."""
    response = await async_client.post(
        "/api/upload/onboarding",
        data={
            "email": "bad@example.com",
            "age": "25",
            "gender": "male",
            "height": "175.0",
            "weight": "999.0",  # fuori range 30–300
            "muscle_tier": "beginner",
        },
        files={"image": ("test.jpg", b"fake", "image/jpeg")},
    )

    assert response.status_code == 422


# ── Complete (non autenticato) ─────────────────────────


@pytest.mark.asyncio
async def test_upload_complete_unauthenticated(async_client: AsyncClient):
    """Un utente non autenticato deve finire in PendingImage con MANUAL_ENTRY."""
    from app.adapters.storage import get_storage_adapter
    from app.main import app

    class MockStorage:
        async def save_image(self, file_data: bytes, filename: str) -> str:
            return filename

        async def get_image_url(self, storage_key: str) -> str:
            return f"mock/{storage_key}"

    app.dependency_overrides[get_storage_adapter] = lambda: MockStorage()

    test_b64 = "data:image/jpeg;base64,LzlqLzRBQVNLWkpSR0FCQUFBQUFRQUJBQUQvMmdDRUFBRUJB"

    response = await async_client.post(
        "/api/upload/complete",
        json={
            "email": "upload_complete@example.com",
            "age": 28,
            "gender": "female",
            "height": 165.0,
            "weight": 58.0,
            "muscle_tier": "beginner",
            "image_base64": test_b64,
            "bf_value": 22.0,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert "user_id" in data
    # Non autenticato → pending, quindi image_id è None
    assert data.get("image_id") is None
    assert data.get("estimate_id") is None
    assert data["message"] == "MSG_UPLOAD_COMPLETED_EMAIL"

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_upload_complete_without_bf(async_client: AsyncClient):
    """Un upload senza BF% opzionale deve comunque andare a buon fine."""
    from app.adapters.storage import get_storage_adapter
    from app.main import app

    class MockStorage:
        async def save_image(self, file_data: bytes, filename: str) -> str:
            return filename

        async def get_image_url(self, storage_key: str) -> str:
            return f"mock/{storage_key}"

    app.dependency_overrides[get_storage_adapter] = lambda: MockStorage()

    test_b64 = "data:image/jpeg;base64,LzlqLzRBQVNLWkpSR0FCQUFBQUFRQUJBQUQvMmdDRUFBRUJB"

    response = await async_client.post(
        "/api/upload/complete",
        json={
            "email": "no_bf@example.com",
            "age": 35,
            "gender": "male",
            "height": 180.0,
            "weight": 90.0,
            "muscle_tier": "intermediate",
            "image_base64": test_b64,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data.get("image_id") is None  # pending
    assert data.get("estimate_id") is None
    assert data["message"] == "MSG_UPLOAD_COMPLETED_EMAIL"

    app.dependency_overrides.clear()


# ── Complete (autenticato) ─────────────────────────────


@pytest.mark.asyncio
async def test_upload_complete_authenticated(async_client: AsyncClient, db_session):
    """Un utente autenticato deve salvare direttamente Image + BfEstimate(MANUAL_ENTRY)."""
    from app.adapters.storage import get_storage_adapter
    from app.main import app
    from sqlalchemy import text

    class MockStorage:
        async def save_image(self, file_data: bytes, filename: str) -> str:
            return filename

        async def get_image_url(self, storage_key: str) -> str:
            return f"mock/{storage_key}"

    app.dependency_overrides[get_storage_adapter] = lambda: MockStorage()

    # 1. Registra, attiva e logga l'utente
    email = "auth_upload@example.com"
    await async_client.post(
        "/api/auth/register",
        json={"email": email, "password": "secure12345678"},
    )
    # Attiva l'utente bypassando la verifica email
    await db_session.execute(
        text(f"UPDATE users SET is_active = true WHERE email = '{email}'")
    )
    await db_session.commit()

    # Login
    login_resp = await async_client.post(
        "/api/auth/login",
        data={"username": email, "password": "secure12345678"},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]

    # 2. Esegui upload come utente autenticato
    test_b64 = "data:image/jpeg;base64,LzlqLzRBQVNLWkpSR0FCQUFBQUFRQUJBQUQvMmdDRUFBRUJB"

    response = await async_client.post(
        "/api/upload/complete",
        json={
            "email": email,
            "age": 30,
            "gender": "male",
            "height": 180.0,
            "weight": 80.0,
            "muscle_tier": "advanced",
            "image_base64": test_b64,
            "bf_value": 12.5,
        },
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["image_id"] is not None  # Salvataggio diretto
    assert data["estimate_id"] is not None  # BF estimate salvata
    assert data["message"] == "MSG_UPLOAD_COMPLETED_PROFILE"

    app.dependency_overrides.clear()
