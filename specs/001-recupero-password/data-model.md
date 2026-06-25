# Data Model: Recupero Password

## Account utente

Existing account entity represented by the `users` table.

### Fields used by this feature

- `id`: Stable account identifier.
- `email`: Unique email address used to request recovery and receive the link.
- `hashed_password`: Stored password hash updated when reset completes.
- `is_active`: Account state. Reset completion sets this to active when a valid token is used.
- `verification_token`: Existing activation token, unchanged by this feature.
- `password_reset_token`: New single-use recovery token for the latest reset request.
- `password_reset_expires_at`: New expiration timestamp for the current reset token.
- `password_reset_requested_at`: New timestamp for the latest accepted reset request, useful for audit and support.

### Validation rules

- `email` must remain unique and valid.
- `hashed_password` must never store plain text.
- `password_reset_token` is nullable and must not be exposed in normal user profile responses.
- `password_reset_expires_at` is required when `password_reset_token` is present.
- A new reset request for the same account replaces the previous reset token.

### State transitions

```text
No active reset
  -> Reset requested
  -> Reset completed
  -> No active reset

Reset requested
  -> New reset requested
  -> Reset requested with only newest token valid

Reset requested
  -> Token expired
  -> No usable reset completion until a new request
```

For inactive accounts:

```text
Inactive account + valid reset completion
  -> Active account + updated password + burned reset token
```

## Password recovery request

Temporary reset state associated with one account.

### Fields

- `email`: Email submitted by the user.
- `token`: Opaque recovery token included in the emailed link.
- `expires_at`: Time after which the token is no longer accepted.
- `requested_at`: Time the latest reset request was accepted.
- `completed_at`: Logical completion moment, represented by clearing the stored token after success.

### Relationships

- Belongs to exactly one account when the email exists.
- Does not create a persisted record for non-existing emails.

### Validation rules

- Requests with invalid email format are rejected before processing.
- Requests for unknown emails return the same user-visible success response as known emails.
- Only the newest token for an account can complete recovery.
- A token can be used once.

## Password recovery email

Message sent to the account email when a known account requests recovery.

### Fields

- `recipient_email`: Account email.
- `reset_url`: Frontend URL containing the reset token as a query parameter.
- `subject`: Password recovery subject.
- `body`: Short instructions, including what to do if the user did not request recovery.

### Validation rules

- The email must not include the password.
- Operator-facing logs must not expose password values or raw token values beyond local console simulation needed for development.
- The reset URL must point to the configured frontend origin.
