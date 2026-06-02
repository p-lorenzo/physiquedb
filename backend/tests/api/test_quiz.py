import pytest
from httpx import AsyncClient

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
    """Verifica il processo di onboarding (creazione utente pending + caricamento immagine)."""
    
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
        files={
            "image": ("test.jpg", b"fake_image_data", "image/jpeg")
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    assert "user_id" in data
    assert "image_id" in data
    assert "message" in data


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
        files={
            "image": ("test.jpg", b"fake_image_data", "image/jpeg")
        }
    )
    
    # 422 Unprocessable Entity
    assert response.status_code == 422
