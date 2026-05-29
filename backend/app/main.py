"""
PhysiqueDB — FastAPI Application Entrypoint

Configures the ASGI application, middleware, and API routers.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import quiz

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


@app.get("/", tags=["root"])
async def root() -> dict[str, str]:
    """Health-check root endpoint."""
    return {"service": "physiquedb-api", "status": "running"}
