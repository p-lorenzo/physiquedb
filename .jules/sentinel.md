## 2026-06-16 - [CRITICAL] Admin Endpoint Missing Authorization
**Vulnerability:** The `/api/admin/*` endpoints were accessible by any authenticated user because the `get_admin_user` dependency simply returned the `current_user` without validating admin status.
**Learning:** The FastAPI `Depends` injection meant the endpoint *appeared* secured with `get_admin_user`, but the implementation of that dependency was just a placeholder.
**Prevention:** Always verify that authorization dependencies actually implement the required checks, and consider using role-based access control (RBAC) or specific environment variables like `ADMIN_EMAILS` to validate elevated privileges.
