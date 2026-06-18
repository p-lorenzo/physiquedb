# PhysiqueDB

**A crowdsourced platform for visual body fat percentage estimation.**

PhysiqueDB lets you estimate your body fat percentage (BF%) through an adaptive binary-search quiz that compares your physique against a curated catalog of images. The community validates estimates through peer-to-peer voting, aggregated via trimmed mean to produce statistically robust reference points.

Built with **FastAPI** (Python) + **React 19** (TypeScript) in a hexagonal architecture.

## Features

- **Adaptive Quiz Wizard** — Upload a photo, answer ~10 binary comparisons ("more fat" / "less fat"), and the system converges on your BF% using a binary search algorithm.
- **Community Gallery** — Browse and vote on other users' physiques. Each image shows a trimmed-mean aggregate of community estimates.
- **AI Image Validation** — Images are validated (LLaVA model) to ensure they show a human with exposed midsection before acceptance.
- **AI-Generated Seed Catalog** — 960+ photorealistic synthetic physiques (ComfyUI + multiple models) spanning age/gender/muscle-tier/BF% combinations bootstrap the reference catalog.
- **User Dashboard** — Track your estimates, votes, and manage your contributions.
- **i18n** — Full English and Italian support.

## Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.11+, FastAPI, SQLAlchemy 2.0 (async), Pydantic v2 |
| **Frontend** | React 19, TypeScript, Vite 8, Tailwind CSS 4, Zustand 5, React Router 7 |
| **Database** | PostgreSQL 15 |
| **Image Storage** | Cloudflare R2 (S3-compatible) |
| **AI Vision** | Ollama (local) / Cloudflare Workers AI |
| **AI Generation** | ComfyUI (Flux.1, FLUX.2 Klein, ERNIE, Pony SDXL, Z-Image Turbo) |
| **Auth** | JWT (HS256) + bcrypt, email verification via Resend |
| **Testing** | Pytest (backend), Vitest (frontend) |

## Quick Start

### Prerequisites

- Python 3.11+
- Node.js 22+
- Docker (for PostgreSQL)

### Setup

```bash
# 1. Start the database
make up-local

# 2. Install backend dependencies
cd backend && pip install -r requirements.txt && cd ..

# 3. Install frontend dependencies
cd frontend && npm install && cd ..

# 4. Configure environment
cp backend/.env.staging.example backend/.env.local
# Edit backend/.env.local with your settings

# 5. Run both servers
make up-local
```

The backend runs at `http://localhost:8000` (Swagger UI at `/docs`).  
The frontend runs at `http://localhost:5173`.

### Key Commands

See the [`Makefile`](Makefile) for all available commands:

| Command | Description |
|---|---|
| `make up-local` | Start DB + backend + frontend |
| `make test` | Run backend tests |
| `make seed-db` | Seed the database with AI-generated images |
| `make clean-orphans` | Remove R2 objects with no DB reference |

## Architecture

The backend follows a **hexagonal (ports & adapters)** architecture:

```
backend/
├── app/
│   ├── domain/         # Pydantic entities & abstract ports
│   ├── adapters/       # SQLAlchemy, S3 storage, AI vision, email
│   ├── routers/        # API endpoints (quiz, auth, upload, gallery, admin)
│   └── core/           # Security (JWT, bcrypt)
├── scripts/            # CLI tools (seeding, cleanup, sync)
└── tests/              # Pytest test suite
```

The frontend is a standard React SPA with route-based page components:

```
frontend/
├── src/
│   ├── components/     # Reusable UI components
│   ├── pages/          # Route pages
│   ├── lib/            # API client, stores, utilities
│   └── locales/        # i18n translations (en, it)
```

## API Documentation

Interactive API docs are available at `/docs` (Swagger) or `/redoc` (ReDoc) when the backend is running.  
A [Bruno](https://www.usebruno.com/) API collection is in the `bruno/` directory for offline exploration.

## Project Status

This project is in active development. The core quiz flow, community gallery, and voting system are functional. The catalog is being populated with AI-generated seed images. Contributions are welcome.

## License

[MIT](LICENSE) © Lorenzo Pesce
