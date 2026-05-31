"""
PhysiqueDB — FastAPI Application Entrypoint

Configures the ASGI application, middleware, and API routers.
"""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.adapters.database import Base, engine
from app.routers import auth, quiz


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Auto-create tables on startup
    async with engine.begin() as conn:
        await conn.run_sync(
            Base.metadata.allfiles
            if hasattr(Base.metadata, "allfiles")
            else Base.metadata.create_all
        )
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

# ── CORS Configuration ─────────────────────────────────
# Legge le origini permesse dall'ambiente (separate da virgola)
# Esempio: ALLOWED_ORIGINS=https://physiquedb.pages.dev,http://localhost:5173
allowed_origins_raw = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173")
origins = [origin.strip() for origin in allowed_origins_raw.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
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
