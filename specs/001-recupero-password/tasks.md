# Tasks: Recupero Password

**Input**: Design documents from `/specs/001-recupero-password/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/password-recovery.openapi.yaml, quickstart.md

**Tests**: Backend API tests are included because the plan identifies token issuance, invalidation, privacy behavior, and account reactivation as security-sensitive validation points. Frontend work is validated through static checks and quickstart scenarios.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare shared request examples and constants for the password recovery feature.

- [X] T001 [P] Add forgot-password Bruno request skeleton in bruno/Auth Forgot Password.bru
- [X] T002 [P] Add reset-password Bruno request skeleton in bruno/Auth Reset Password.bru
- [X] T003 Define password recovery response/error code names in backend/app/routers/auth.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core persistence, token, and email infrastructure required before any user story can be completed.

**CRITICAL**: No user story work can begin until this phase is complete.

- [X] T004 Add password_reset_token, password_reset_expires_at, and password_reset_requested_at fields to DBUser in backend/app/adapters/db_models.py
- [X] T005 Add secure password reset token generation and expiry helper functions in backend/app/core/security.py
- [X] T006 Extend EmailPort with send_password_reset_email in backend/app/domain/ports.py
- [X] T007 Implement send_password_reset_email for ConsoleEmailAdapter in backend/app/adapters/email.py
- [X] T008 Implement send_password_reset_email for ResendEmailAdapter in backend/app/adapters/email.py
- [X] T009 [P] Add password recovery translation keys to frontend/src/locales/en/translation.json
- [X] T010 [P] Add password recovery translation keys to frontend/src/locales/it/translation.json

**Checkpoint**: Persistence fields, token helpers, email port/adapters, and frontend copy are ready for story implementation.

---

## Phase 3: User Story 1 - Richiedere il recupero dalla login (Priority: P1) MVP

**Goal**: A user can click a recovery link on the login page, submit an email, and receive a neutral confirmation that does not reveal whether the account exists.

**Independent Test**: Open `/login`, select the recovery link, submit both an existing and non-existing valid email, and confirm both attempts show the same neutral user-visible message without requiring authentication.

### Tests for User Story 1

- [X] T011 [P] [US1] Add API test for neutral forgot-password response for existing and non-existing emails in backend/tests/api/test_auth.py
- [X] T012 [P] [US1] Add API test for forgot-password email validation failure in backend/tests/api/test_auth.py

### Implementation for User Story 1

- [X] T013 [US1] Add ForgotPasswordRequest and ForgotPasswordResponse schemas in backend/app/routers/auth.py
- [X] T014 [US1] Implement POST /api/auth/forgot-password with neutral response behavior in backend/app/routers/auth.py
- [X] T015 [US1] Ensure forgot-password issues a new reset token only for existing accounts in backend/app/routers/auth.py
- [X] T016 [US1] Add forgot-password API helper function in frontend/src/lib/api.ts
- [X] T017 [US1] Add clickable password recovery entry point to the login page in frontend/src/pages/LoginPage.tsx
- [X] T018 [US1] Add email request form, validation, loading state, error state, and neutral success state in frontend/src/pages/LoginPage.tsx
- [X] T019 [US1] Wire Auth Forgot Password.bru to POST /api/auth/forgot-password in bruno/Auth Forgot Password.bru

**Checkpoint**: User Story 1 is functional and independently testable from the login page.

---

## Phase 4: User Story 2 - Usare il link email con token precompilato (Priority: P1)

**Goal**: A known account receives a reset email with a prefilled token link, and the reset page recognizes the token from the URL without manual code entry.

**Independent Test**: Request recovery for an existing account, open the reset URL from the local simulated email, and confirm the reset page accepts the token from the query string; missing or invalid token states show a clear path back to recovery request.

### Tests for User Story 2

- [X] T020 [P] [US2] Add API test that forgot-password stores a reset token and requested timestamp for an existing account in backend/tests/api/test_auth.py
- [X] T021 [P] [US2] Add API test that a second forgot-password request supersedes the previous reset token in backend/tests/api/test_auth.py

### Implementation for User Story 2

- [X] T022 [US2] Build reset URL with token for password recovery emails in backend/app/adapters/email.py
- [X] T023 [US2] Add ResetPasswordPage route import and /reset-password route in frontend/src/App.tsx
- [X] T024 [US2] Create ResetPasswordPage token loading, missing-token state, and invalid-token navigation affordance in frontend/src/pages/ResetPasswordPage.tsx
- [X] T025 [US2] Add reset-password API helper function in frontend/src/lib/api.ts
- [X] T026 [US2] Add localized reset page title, invalid token, and request-new-link copy in frontend/src/locales/en/translation.json
- [X] T027 [US2] Add localized reset page title, invalid token, and request-new-link copy in frontend/src/locales/it/translation.json

**Checkpoint**: User Story 2 provides a dedicated token-prefilled reset page and email link flow.

---

## Phase 5: User Story 3 - Riattivare l'account e cambiare password (Priority: P1)

**Goal**: A valid reset token lets the user set a new password, burns the token, and reactivates the account when it was inactive.

**Independent Test**: Complete reset with a valid token for both active and inactive accounts, confirm login succeeds with the new password, and confirm reused, stale, expired, missing, or invalid tokens do not change the account.

### Tests for User Story 3

- [X] T028 [P] [US3] Add API test for successful reset-password updating password and burning token in backend/tests/api/test_auth.py
- [X] T029 [P] [US3] Add API test for reset-password reactivating an inactive account in backend/tests/api/test_auth.py
- [X] T030 [P] [US3] Add API test for rejected invalid, reused, expired, and superseded reset tokens in backend/tests/api/test_auth.py
- [X] T031 [P] [US3] Add API test for reset-password password minimum validation in backend/tests/api/test_auth.py

### Implementation for User Story 3

- [X] T032 [US3] Add ResetPasswordRequest schema in backend/app/routers/auth.py
- [X] T033 [US3] Implement POST /api/auth/reset-password token lookup, expiry check, password update, reactivation, and token burn in backend/app/routers/auth.py
- [X] T034 [US3] Add reset password form fields, password confirmation validation, loading state, and success state in frontend/src/pages/ResetPasswordPage.tsx
- [X] T035 [US3] Add reset-password form copy, mismatch error, length error, success copy, and submit labels in frontend/src/locales/en/translation.json
- [X] T036 [US3] Add reset-password form copy, mismatch error, length error, success copy, and submit labels in frontend/src/locales/it/translation.json
- [X] T037 [US3] Wire Auth Reset Password.bru to POST /api/auth/reset-password in bruno/Auth Reset Password.bru

**Checkpoint**: All user stories are independently functional and the full password recovery flow is complete.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final validation, cleanup, and contract alignment across the feature.

- [X] T038 [P] Verify backend response payloads and status codes match specs/001-recupero-password/contracts/password-recovery.openapi.yaml
- [ ] T039 [P] Verify quickstart Scenario 1 and Scenario 2 manually from specs/001-recupero-password/quickstart.md
- [ ] T040 [P] Verify quickstart Scenario 3, Scenario 4, and Scenario 5 manually from specs/001-recupero-password/quickstart.md
- [ ] T041 Run backend test suite with make test using Makefile
- [X] T042 Run frontend lint and build scripts from frontend/package.json
- [X] T043 Review password recovery logs to ensure password values and raw tokens are not emitted outside local console email simulation in backend/app/adapters/email.py

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies; T001 and T002 can run in parallel.
- **Foundational (Phase 2)**: Depends on Phase 1; blocks all user stories.
- **User Stories (Phase 3-5)**: Depend on Phase 2. They can be implemented in priority order for lowest integration risk.
- **Polish (Phase 6)**: Depends on all desired user stories being complete.

### User Story Dependencies

- **User Story 1 (P1)**: Starts after Foundational; creates the request entry point and forgot-password API.
- **User Story 2 (P1)**: Starts after Foundational and benefits from US1 token issuance; can build reset page route and email URL independently once API contract is known.
- **User Story 3 (P1)**: Starts after Foundational and uses tokens issued by US1/US2; completes the account update and reactivation behavior.

### Within Each User Story

- Tests should be written before implementation tasks in the same story.
- Backend schemas before endpoints.
- API helpers before frontend submit integration.
- Translation keys before final UI copy verification.
- Bruno request files can be finalized after endpoint payloads are implemented.

### Parallel Opportunities

- T001 and T002 can run in parallel.
- T009 and T010 can run in parallel.
- US1 tests T011 and T012 can run in parallel before US1 implementation.
- US2 tests T020 and T021 can run in parallel before US2 implementation.
- US3 tests T028, T029, T030, and T031 can run in parallel before US3 implementation.
- Translation tasks T026/T027 and T035/T036 can run in parallel by language file.
- Polish validations T038, T039, and T040 can run in parallel after implementation.

---

## Parallel Example: User Story 1

```bash
Task: "T011 [P] [US1] Add API test for neutral forgot-password response for existing and non-existing emails in backend/tests/api/test_auth.py"
Task: "T012 [P] [US1] Add API test for forgot-password email validation failure in backend/tests/api/test_auth.py"
```

## Parallel Example: User Story 2

```bash
Task: "T020 [P] [US2] Add API test that forgot-password stores a reset token and requested timestamp for an existing account in backend/tests/api/test_auth.py"
Task: "T021 [P] [US2] Add API test that a second forgot-password request supersedes the previous reset token in backend/tests/api/test_auth.py"
```

## Parallel Example: User Story 3

```bash
Task: "T028 [P] [US3] Add API test for successful reset-password updating password and burning token in backend/tests/api/test_auth.py"
Task: "T029 [P] [US3] Add API test for reset-password reactivating an inactive account in backend/tests/api/test_auth.py"
Task: "T030 [P] [US3] Add API test for rejected invalid, reused, expired, and superseded reset tokens in backend/tests/api/test_auth.py"
Task: "T031 [P] [US3] Add API test for reset-password password minimum validation in backend/tests/api/test_auth.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 and Phase 2.
2. Complete Phase 3 for User Story 1.
3. Validate `/login` recovery request behavior with existing and non-existing emails.
4. Stop and review before adding email-link and reset completion flows.

### Incremental Delivery

1. Complete shared infrastructure.
2. Deliver US1: login link and neutral forgot-password request.
3. Deliver US2: reset email link and token-prefilled page.
4. Deliver US3: password update, token burn, and inactive account reactivation.
5. Run Phase 6 validation before release.

### Parallel Team Strategy

1. One developer handles backend auth schema/endpoints in backend/app/routers/auth.py.
2. One developer handles email port/adapters in backend/app/domain/ports.py and backend/app/adapters/email.py.
3. One developer handles frontend route, login integration, and translations in frontend/src/.
4. Coordinate carefully on shared files: backend/tests/api/test_auth.py, frontend/src/lib/api.ts, and translation JSON files.

## Notes

- Every task above includes a concrete file path and follows the required checkbox format.
- Tasks marked [P] avoid direct dependency on incomplete tasks and target independent files or independently addable test cases.
- Existing register/login/activate behavior must continue to pass while adding recovery behavior.
