"""
PhysiqueDB — FastAPI Application Entrypoint

Configures the ASGI application, middleware, and API routers.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.adapters.database import engine, Base
from app.adapters import db_models  # Ensures models are imported for metadata creation
from app.routers import quiz, auth

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Auto-create tables on startup (very useful for local development & MVP phase)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Dispose connection pools on shutdown
    await engine.dispose()

# ── Application factory ────────────────────────────────
app = FastAPI(
    title="PhysiqueDB API",
    description=(
        "API per la stima visiva della composizione corporea (BF%) "
        "tramite quiz adattivo e database collaborativo di immagini."
    ),
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── CORS — permissivo in sviluppo, da restringere in produzione ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ─────────────────────────────────────────────
app.include_router(quiz.router)
app.include_router(auth.router)


@app.get("/", tags=["root"])
async def root() -> dict[str, str]:
    """Health-check root endpoint."""
    return {"service": "physiquedb-api", "status": "running"}
