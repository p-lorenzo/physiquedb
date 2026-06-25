# Research: Recupero Password

## Decision: Reuse the existing auth flow shape

**Rationale**: The product already has registration, login, and account activation in `backend/app/routers/auth.py`, with password hashing in `backend/app/core/security.py`. The reset flow should use the same password rules and user response conventions so users see consistent behavior and tests can extend existing auth coverage.

**Alternatives considered**:

- Create a separate auth module: rejected because the current auth router already owns adjacent account lifecycle actions.
- Add support-only password resets: rejected because the feature requires self-service recovery.

## Decision: Store reset state on the user account

**Rationale**: The current account verification token is stored on `DBUser.verification_token`, and the feature explicitly asks for a token similar to verify. Adding reset token metadata to the user account is the smallest change that supports single-use tokens, newest-link-wins behavior, and account reactivation.

**Alternatives considered**:

- Dedicated password reset request table: useful for richer audit/history, but unnecessary for the requested single active token behavior.
- Reuse `verification_token`: rejected because verification and password recovery are distinct flows and could invalidate each other accidentally.

## Decision: Add a password recovery email method to `EmailPort`

**Rationale**: Email delivery is already abstracted through `EmailPort`, with console and Resend adapters. Adding a reset-specific method keeps the backend hexagonal boundary intact and lets local development log the reset URL like verification URLs.

**Alternatives considered**:

- Send email directly from the auth router: rejected because it bypasses the existing port/adapter design.
- Reuse the verification email method: rejected because subject, destination path, and user intent differ.

## Decision: Use neutral forgot-password responses

**Rationale**: The spec requires not revealing whether an account exists. The request flow should return the same visible success message for existing and non-existing emails, while only sending email when an account exists.

**Alternatives considered**:

- Return `404` for unknown email: rejected due to account enumeration risk.
- Return separate UI messages for inactive accounts: rejected because reset completion handles reactivation with a valid token.

## Decision: Add a dedicated reset password frontend route

**Rationale**: The current `/verify?token=...` page is activation-specific. A dedicated `/reset-password?token=...` route keeps copy, error states, and completion behavior clear while reusing the same token-prefill interaction pattern.

**Alternatives considered**:

- Overload `/verify`: rejected because reset and activation have different user intent and error messages.
- Put the token form inside `/login`: rejected because completion needs a focused password update flow.

## Decision: Validate with backend API tests plus route-level frontend checks

**Rationale**: Existing auth behavior is covered by pytest API tests. The highest-risk logic is backend token issuance, invalidation, password update, and reactivation, so pytest should carry the main automated coverage. Frontend checks should verify link placement, route wiring, translations, and happy/error UI states.

**Alternatives considered**:

- Full browser automation only: rejected because the repository does not currently show an established frontend E2E harness.
- Manual-only validation: rejected because token invalidation and privacy behavior are security-sensitive.
