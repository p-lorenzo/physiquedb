## 2024-06-12 - Overly Permissive CORS Regex
**Vulnerability:** CORS allow_origin_regex was set to `r"https://([a-z0-9-]+\.)?physiquedb\.pages\.dev"` which allows `https://physiquedb.pages.dev.attacker.com` because `re.match` matches the start of the string but does not implicitly enforce the end.
**Learning:** When using regex to validate CORS origins (especially in FastAPI/Starlette), always ensure the pattern is anchored at both the beginning (`^`) and the end (`$`) of the string to prevent domain prefix spoofing.
**Prevention:** Always use exact anchors in regexes representing origins. e.g. `r"^https://([a-z0-9-]+\.)?physiquedb\.pages\.dev$"`.
