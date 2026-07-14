## 2024-06-21 - Hardcoded JWT Secret Key Fallback in Security Core
**Vulnerability:** Found a hardcoded JWT secret key fallback in `backend/app/core/security.py`. If the `JWT_SECRET_KEY` environment variable was accidentally omitted in a production or staging environment, the application would silently start and use a known, hardcoded secret (`super_secret_physiquedb_development_key_change_me`). This would allow anyone to forge valid JWT access tokens, leading to a critical authentication bypass.
**Learning:** Hardcoded default values for critical secrets can create "silent failures" where a misconfiguration turns into a critical vulnerability without the system owner noticing.
**Prevention:** Always fail securely and visibly. The application must refuse to start (e.g., by throwing a `ValueError`) if critical environment variables are missing in production, rather than falling back to an insecure default. Explicitly restrict insecure defaults to `local` or `test` environments only.
## 2024-06-24 - CORS Regex Origin Spoofing
**Vulnerability:** FastAPI CORSMiddleware allow_origin_regex was vulnerable to origin spoofing because it lacked strict start/end anchors.
**Learning:** The underlying re.match in FastAPI/Starlette implicitly anchors only at the beginning of the string, allowing suffix spoofing (e.g. https://physiquedb.pages.dev.attacker.com).
**Prevention:** Always use explicit start (^) and end ($) string anchors in allow_origin_regex configurations.
