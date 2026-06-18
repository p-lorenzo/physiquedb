## 2026-06-18 - [CORS Regex Bypass]
**Vulnerability:** The CORS  in `backend/app/main.py` was missing boundary anchors, specifically the end anchor (`$`). It was configured as `r"https://([a-z0-9-]+\.)?physiquedb\.pages\.dev"`. Because Python's regex functions often allow partial matches (or suffix extensions when not anchored), an attacker could bypass CORS by hosting a site at `https://physiquedb.pages.dev.malicious.com`.
**Learning:** Always anchor regex patterns used for security checks, particularly domain validation and CORS origins, using both `^` and `$`. This prevents suffix-based spoofing where an attacker appends their own domain to the trusted domain.
**Prevention:** Ensure all CORS `allow_origin_regex` configurations use strict `^` and `$` anchors.
## $(date +'%Y-%m-%d') - [CORS Regex Bypass]
**Vulnerability:** The CORS `allow_origin_regex` in `backend/app/main.py` was missing boundary anchors, specifically the end anchor (`$`). It was configured as `r"https://([a-z0-9-]+\.)?physiquedb\.pages\.dev"`. Because Python's regex functions often allow partial matches (or suffix extensions when not anchored), an attacker could bypass CORS by hosting a site at `https://physiquedb.pages.dev.malicious.com`.
**Learning:** Always anchor regex patterns used for security checks, particularly domain validation and CORS origins, using both `^` and `$`. This prevents suffix-based spoofing where an attacker appends their own domain to the trusted domain.
**Prevention:** Ensure all CORS `allow_origin_regex` configurations use strict `^` and `$` anchors.
