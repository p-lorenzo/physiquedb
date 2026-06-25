# Implementation Plan: Recupero Password

**Branch**: `(none)` | **Date**: 2026-06-25 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `/specs/001-recupero-password/spec.md`

## Summary

Add a self-service password recovery flow for email/password accounts. The implementation extends the existing authentication flow with a clickable link on the login page, a neutral email request flow, a tokenized reset link similar to the current verify flow, and a completion page that updates the password, burns the token, and reactivates inactive accounts when the token is valid.

## Technical Context

**Language/Version**: Python 3.11+ backend; TypeScript 6.0 with React 19 frontend

**Primary Dependencies**: FastAPI, Pydantic v2, SQLAlchemy 2 async, python-jose, passlib/bcrypt, Resend email adapter; React Router 7, Axios, Zustand, i18next, Tailwind CSS 4

**Storage**: PostgreSQL 15 in production/local Docker; SQLite-compatible async test setup via pytest fixtures where existing tests use it

**Testing**: pytest + pytest-asyncio + httpx for backend API tests; frontend validation through TypeScript build, ESLint, and route-level manual quickstart checks

**Target Platform**: Web application with FastAPI API server and Vite React SPA

**Project Type**: Full-stack web application with hexagonal backend ports/adapters and route-based frontend pages

**Performance Goals**: Recovery request feedback visible within 2 seconds under normal local/staging conditions; valid reset completion visible within 2 seconds after submission; no account enumeration through timing-irrelevant visible messages

**Constraints**: Token must be single-use; newer token invalidates older reset links for the same account; responses must not reveal whether an email exists; password minimum remains aligned with existing account activation and registration rules; token/password values must not appear in operator-facing logs

**Scale/Scope**: One auth feature spanning login UI, reset request page or panel, reset completion page, auth API, user persistence fields, email port/adapter, Bruno examples, translations, and backend tests

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

The constitution file currently contains placeholder principles and no enforceable project-specific gates. The plan therefore applies the repository's documented architecture and quality expectations:

- Hexagonal boundary respected: email delivery remains behind `EmailPort` and adapters.
- Existing auth patterns reused: password hashing, token-style links, and active account handling follow current auth code.
- User-facing behavior remains testable through API tests and quickstart scenarios.
- No unjustified complexity introduced: the feature is implemented inside existing backend/frontend projects.

Gate status before Phase 0: PASS.

## Project Structure

### Documentation (this feature)

```text
specs/001-recupero-password/
+-- plan.md
+-- research.md
+-- data-model.md
+-- quickstart.md
+-- contracts/
|   +-- password-recovery.openapi.yaml
+-- tasks.md
```

### Source Code (repository root)

```text
backend/
+-- app/
|   +-- adapters/
|   |   +-- db_models.py
|   |   +-- email.py
|   +-- core/
|   |   +-- security.py
|   +-- domain/
|   |   +-- ports.py
|   +-- routers/
|       +-- auth.py
+-- tests/
    +-- api/
        +-- test_auth.py

frontend/
+-- src/
|   +-- App.tsx
|   +-- lib/
|   |   +-- api.ts
|   +-- locales/
|   |   +-- en/translation.json
|   |   +-- it/translation.json
|   +-- pages/
|       +-- LoginPage.tsx
|       +-- ResetPasswordPage.tsx

bruno/
+-- Auth Forgot Password.bru
+-- Auth Reset Password.bru
```

**Structure Decision**: Use the existing full-stack web application layout. Backend auth capabilities stay in `backend/app/routers/auth.py`, persistence in `backend/app/adapters/db_models.py`, and email delivery in `backend/app/domain/ports.py` plus `backend/app/adapters/email.py`. Frontend work adds a route page for reset completion and a login-page link/request entry point using the existing API client and i18n files.

## Complexity Tracking

No constitution violations or extra projects are required.

## Phase 0 Research

See [research.md](./research.md). All technical choices are resolved from the current repository patterns; no open clarification items remain.

## Phase 1 Design

See [data-model.md](./data-model.md), [contracts/password-recovery.openapi.yaml](./contracts/password-recovery.openapi.yaml), and [quickstart.md](./quickstart.md).

## Post-Design Constitution Check

Design remains within the current architecture:

- Backend API changes are bounded to auth and existing persistence/email seams.
- The data model reuses the existing `users` table pattern for tokenized account flows.
- The public contract uses neutral forgot-password responses to protect privacy.
- Validation scenarios cover active account reset, inactive account reactivation, invalid token, token reuse, and non-existent email behavior.

Gate status after Phase 1: PASS.
