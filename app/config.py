"""Environment-driven configuration. The server keeps no database."""

from __future__ import annotations

import json
import logging
import os
import secrets

log = logging.getLogger("resume-mcp")


def _json_env(name: str) -> dict:
    raw = os.environ.get(name, "").strip()
    if not raw:
        return {}
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"{name} must be valid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise RuntimeError(f"{name} must be a JSON object")
    return value


PORT = int(os.environ.get("PORT", "8000"))
BASE_URL = os.environ.get("PUBLIC_BASE_URL", f"http://localhost:{PORT}").rstrip("/")

# Only for local testing. Never set in production.
AUTH_DISABLED = os.environ.get("AUTH_DISABLED") == "1"

# Optional: restrict sign-in to these Overleaf account emails (comma separated). Empty = any account.
ALLOWED_EMAILS = {e.strip().lower() for e in os.environ.get("ALLOWED_EMAILS", "").split(",") if e.strip()}

# Local testing only (AUTH_DISABLED=1): a cookie to use when there is no signed-in user.
OVERLEAF_COOKIE_DEFAULT = os.environ.get("OVERLEAF_COOKIE", "").strip()
OVERLEAF_BASE = os.environ.get("OVERLEAF_BASE_URL", "https://www.overleaf.com").rstrip("/")

# Hosts the server may fetch template sources from (SSRF guard).
TEMPLATE_HOSTS = {
    h.strip().lower()
    for h in os.environ.get(
        "TEMPLATE_HOSTS",
        "www.overleaf.com,overleaf.com,raw.githubusercontent.com,gist.githubusercontent.com,github.com",
    ).split(",")
    if h.strip()
}

_secret = os.environ.get("APP_SECRET", "")
if not _secret:
    if AUTH_DISABLED or BASE_URL.startswith("http://localhost"):
        _secret = secrets.token_hex(32)
        log.warning("APP_SECRET not set; using a random one (links die on restart).")
    else:
        raise RuntimeError("APP_SECRET must be set (a long random string).")
SECRET: str = _secret

COMPILE_TIMEOUT = int(os.environ.get("COMPILE_TIMEOUT", "180"))
