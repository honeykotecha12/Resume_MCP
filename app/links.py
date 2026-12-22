"""Self-contained signed links, so no storage is needed.

The payload (compressed LaTeX) lives inside the URL itself, signed with
HMAC-SHA256. Rotating APP_SECRET invalidates every link at once.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import zlib

from . import config

_SIG_LEN = 16
MAX_TOKEN_CHARS = 60_000


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def _unb64(text: str) -> bytes:
    return base64.urlsafe_b64decode(text + "=" * (-len(text) % 4))


def _sig(kind: str, body: bytes) -> bytes:
    return hmac.new(config.SECRET.encode(), kind.encode() + b"\0" + body, hashlib.sha256).digest()[:_SIG_LEN]


def make_token(kind: str, text: str) -> str:
    body = zlib.compress(text.encode("utf-8"), 9)
    return _b64(body + _sig(kind, body))


def read_token(kind: str, token: str) -> str | None:
    if len(token) > MAX_TOKEN_CHARS:
        return None
    try:
        raw = _unb64(token)
    except Exception:
        return None
    if len(raw) <= _SIG_LEN:
        return None
    body, sig = raw[:-_SIG_LEN], raw[-_SIG_LEN:]
    if not hmac.compare_digest(sig, _sig(kind, body)):
        return None
    try:
        # Bound decompression to avoid zip bombs.
        d = zlib.decompressobj()
        out = d.decompress(body, 2_000_000)
        if d.unconsumed_tail:
            return None
        return out.decode("utf-8")
    except Exception:
        return None


def tex_url(tex: str, name: str = "main.tex") -> str:
    return f"{config.BASE_URL}/f/{make_token('tex', tex)}/{name}"


def pdf_url(tex: str, name: str = "resume.pdf") -> str:
    return f"{config.BASE_URL}/p/{make_token('pdf', tex)}/{name}"
