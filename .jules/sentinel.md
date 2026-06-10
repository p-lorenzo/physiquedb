## 2024-05-18 - [Critical] CORS Origin Regex Vulnerability
**Vulnerability:** The CORS configuration used a regex without start and end anchors (`^` and `$`), allowing requests from malicious domains like `https://physiquedb.pages.dev.evil.com`.
**Learning:** Regular expressions for origin matching in CORS configuration must be strictly anchored to avoid matching unintended substrings or domains.
**Prevention:** Always use `^` and `$` to wrap origin matching regular expressions to ensure exact matching and prevent subdomain bypass attacks.
