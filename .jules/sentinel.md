## 2025-06-20 - Fix CORS regex misconfiguration
**Vulnerability:** The FastAPI `CORSMiddleware` setup used an insecure regex `r"https://([a-z0-9-]+\.)?physiquedb\.pages\.dev"` which lacked start and end anchors. This allowed an attacker to host a website like `https://physiquedb.pages.dev.attacker.com` and bypass the CORS mechanism to make requests with credentials.
**Learning:** Regular expressions for CORS must strictly anchor at both the beginning (`^`) and end (`$`) of the pattern to prevent domain suffix and prefix attacks.
**Prevention:** Always use `^` and `$` in `allow_origin_regex` to ensure the exact domain is matched and review CORS regexes carefully.
