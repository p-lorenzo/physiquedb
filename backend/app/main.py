"""
PhysiqueDB — FastAPI Application Entrypoint

Configures the ASGI application, middleware, and API routers.
"""

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import inspect, text

from app.adapters.database import Base, engine
from app.routers import auth, gallery, quiz, upload, admin

# ── Logging Setup ──────────────────────────────────────
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def _get_missing_user_columns(sync_conn) -> set[str]:
    existing = {column["name"] for column in inspect(sync_conn).get_columns("users")}
    required = {
        "password_reset_token",
        "password_reset_expires_at",
        "password_reset_requested_at",
    }
    return required - existing


@asynccontextmanager
async def lifespan(_app: FastAPI):
    # Auto-create tables on startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        missing_user_columns = await conn.run_sync(_get_missing_user_columns)
        if "password_reset_token" in missing_user_columns:
            await conn.execute(
                text("ALTER TABLE users ADD COLUMN password_reset_token VARCHAR(255)")
            )
        if "password_reset_expires_at" in missing_user_columns:
            await conn.execute(
                text("ALTER TABLE users ADD COLUMN password_reset_expires_at TIMESTAMP")
            )
        if "password_reset_requested_at" in missing_user_columns:
            await conn.execute(
                text("ALTER TABLE users ADD COLUMN password_reset_requested_at TIMESTAMP")
            )
        await conn.execute(
            text(
                "CREATE INDEX IF NOT EXISTS ix_users_password_reset_token "
                "ON users (password_reset_token)"
            )
        )
    yield
    # Dispose connection pools on shutdown
    await engine.dispose()


# ── Application factory ────────────────────────────────
app = FastAPI(
    title="PhysiqueDB API",
    description=(
        "API per la stima visiva della composizione corporea (BF%) "
        + "tramite quiz adattivo e database collaborativo di immagini."
    ),
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── CORS Configuration ─────────────────────────────────
allowed_origins_raw = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173")
origins = [origin.strip() for origin in allowed_origins_raw.split(",")]

logger.info("CORS: Allowed origins are: %s", origins)

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    # Permette sia il dominio principale che i sottodomini di Cloudflare Pages
    allow_origin_regex=r"^https://([a-z0-9-]+\.)?physiquedb\.pages\.dev$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ─────────────────────────────────────────────
app.include_router(quiz.router)
app.include_router(auth.router)
app.include_router(gallery.router)
app.include_router(upload.router)
app.include_router(admin.router)

# ── Static Files (Local Dev) ────────────────────────────
if os.getenv("ENVIRONMENT") == "local":
    # Ensure uploads dir exists before mounting
    os.makedirs("uploads", exist_ok=True)
    app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.get("/", tags=["root"])
async def root() -> dict[str, str]:
    """Health-check root endpoint."""
    return {"service": "physiquedb-api", "status": "running"}
