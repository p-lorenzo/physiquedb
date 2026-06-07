from io import BytesIO

import pytest
from app.domain.ports import ImageAnalysisPort
from app.routers.quiz import get_vision_adapter
from httpx import AsyncClient
from PIL import Image


# Helper to create a valid small JPEG
def create_test_image() -> bytes:
    file = BytesIO()
    image = Image.new("RGB", (100, 100), color="red")
    image.save(file, "jpeg")
    return file.getvalue()


class MockVisionAdapter(ImageAnalysisPort):
    async def validate_physique_image(self, file_data: bytes) -> tuple[bool, str]:
        return True, "YES: Test image is valid"


@pytest.mark.asyncio
async def test_quiz_health(async_client: AsyncClient):
    """Verifica che il sottomodulo Quiz sia attivo e risponda correttamente."""
    response = await async_client.get("/api/quiz/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["module"] == "quiz"


@pytest.mark.asyncio
async def test_quiz_onboarding_success(async_client: AsyncClient):
    """Verifica il processo di onboarding (solo validazione e ottimizzazione)."""
    from app.main import app

    app.dependency_overrides[get_vision_adapter] = lambda: MockVisionAdapter()

    test_image = create_test_image()

    response = await async_client.post(
        "/api/quiz/onboarding",
        data={
            "email": "onboarding@example.com",
            "age": "25",
            "gender": "male",
            "height": "180.5",
            "weight": "75.0",
            "muscle_tier": "intermediate",
        },
        files={"image": ("test.jpg", test_image, "image/jpeg")},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "validated"
    assert "optimized_image" in data
    assert "message" in data

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_quiz_complete_success(async_client: AsyncClient):
    """Verifica la chiusura atomica del quiz (non autenticato)."""
    from app.main import app
    from app.adapters.storage import get_storage_adapter

    class MockStorageAdapter:
        async def save_image(self, file_data: bytes, filename: str) -> str:
            return filename

        async def get_image_url(self, storage_key: str) -> str:
            return f"mock_url/{storage_key}"

    app.dependency_overrides[get_storage_adapter] = lambda: MockStorageAdapter()

    test_image_b64 = "data:image/jpeg;base64,LzlqLzRBQVNLWkpSR0FCQUFBQUFRQUJBQUQvMmdDRUFBRUJB"  # Dummy valid-ish b64

    response = await async_client.post(
        "/api/quiz/complete",
        json={
            "email": "complete@example.com",
            "age": 25,
            "gender": "male",
            "height": 180.5,
            "weight": 75.0,
            "muscle_tier": "intermediate",
            "image_base64": test_image_b64,
            "bf_value": 15.5,
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert "user_id" in data
    # L'utente non è autenticato, quindi il quiz va in pending e non ha image_id
    assert data.get("image_id") is None
    assert "message" in data

    app.dependency_overrides.clear()


@pytest.mark.asyncio
async def test_quiz_onboarding_invalid_data(async_client: AsyncClient):
    """Verifica che dati invalidi (es. altezza eccessiva) vengano respinti."""

    response = await async_client.post(
        "/api/quiz/onboarding",
        data={
            "email": "onboarding2@example.com",
            "age": "25",
            "gender": "male",
            "height": "999.0",  # Invalid height
            "weight": "75.0",
            "muscle_tier": "intermediate",
        },
        files={"image": ("test.jpg", b"fake", "image/jpeg")},
    )

    # 422 Unprocessable Entity (Pydantic/FastAPI validation)
    assert response.status_code == 422
