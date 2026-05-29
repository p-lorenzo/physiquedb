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
async def test_quiz_session_male(async_client: AsyncClient):
    """Verifica l'avvio della sessione quiz per un utente maschile."""
    response = await async_client.post(
        "/api/quiz/session",
        json={
            "gender": "male",
            "muscle_tier": "intermediate",
            "age": 25,
            "height": 180.5,
            "weight": 75.0
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["session_id"] is not None
    assert data["bf_min"] == 4.0
    assert data["bf_max"] == 40.0


@pytest.mark.asyncio
async def test_quiz_session_female(async_client: AsyncClient):
    """Verifica l'avvio della sessione quiz per un utente femminile, dove i range sono fisiologicamente diversi."""
    response = await async_client.post(
        "/api/quiz/session",
        json={
            "gender": "female",
            "muscle_tier": "beginner",
            "age": 30,
            "height": 165.0,
            "weight": 55.0
        }
    )
    assert response.status_code == 201
    data = response.json()
    assert data["session_id"] is not None
    assert data["bf_min"] == 10.0
    assert data["bf_max"] == 48.0


@pytest.mark.asyncio
async def test_quiz_session_invalid_age(async_client: AsyncClient):
    """Verifica che il payload venga validato da Pydantic (es. età troppo bassa)."""
    response = await async_client.post(
        "/api/quiz/session",
        json={
            "gender": "male",
            "muscle_tier": "intermediate",
            "age": 10,
            "height": 180.5,
            "weight": 75.0
        }
    )
    # L'API FastAPI restituisce 422 Unprocessable Entity per errori di validazione di Pydantic
    assert response.status_code == 422
