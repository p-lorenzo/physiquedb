# Quickstart: Recupero Password

## Prerequisites

- Backend dependencies installed in `backend/.venv`.
- Frontend dependencies installed with `npm install` in `frontend/`.
- Local environment configured as described in `README.md`.
- Local stack can be started with `make up-local`.

## Validation Commands

Run backend auth tests:

```bash
make test
```

Run frontend static checks:

```bash
cd frontend
npm run lint
npm run build
```

## Manual End-to-End Scenarios

### Scenario 1: Request recovery from login

1. Start the local stack with `make up-local`.
2. Open `http://localhost:5173/login`.
3. Confirm a visible password recovery link is present.
4. Open the recovery request flow.
5. Submit a valid email for an existing account.
6. Expect a neutral confirmation message saying that instructions will be sent if the account exists.
7. Submit a valid email for a non-existing account.
8. Expect the same visible confirmation message.

### Scenario 2: Complete reset with emailed token

1. Request password recovery for an existing account.
2. In local development, read the simulated email output and open the reset URL.
3. Confirm the page loads with the token prefilled from the URL.
4. Enter a new valid password and confirmation.
5. Submit the form.
6. Expect success and confirm login works with the new password.

### Scenario 3: Reactivate inactive account

1. Prepare an inactive account with an email/password identity.
2. Request password recovery for that account.
3. Open the reset URL and set a new valid password.
4. Confirm the account is active after completion.
5. Confirm login succeeds with the new password.

### Scenario 4: Reject stale, reused, or invalid token

1. Request two reset links for the same account.
2. Open the older link and attempt reset.
3. Expect an invalid-token style error and no password change.
4. Open the newest link and complete reset.
5. Attempt to use the same newest link again.
6. Expect an invalid-token style error.

### Scenario 5: Password validation

1. Open a valid reset link.
2. Submit mismatched password and confirmation values.
3. Expect a visible mismatch error and no account update.
4. Submit a password shorter than the product minimum.
5. Expect a visible validation error and no account update.

## Expected Artifact Coverage

- API behavior follows [contracts/password-recovery.openapi.yaml](./contracts/password-recovery.openapi.yaml).
- Persistence and state transitions follow [data-model.md](./data-model.md).
- The feature spec remains the source of user-facing acceptance criteria in [spec.md](./spec.md).
