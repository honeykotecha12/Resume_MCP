"""Fetch a LaTeX template's main source from a link (Overleaf gallery page or raw .tex)."""

from __future__ import annotations

import html
import re
from urllib.parse import urlparse

import httpx

from . import config

_UA = {"User-Agent": "Mozilla/5.0 (resume-mcp)"}
_cache: dict[str, str] = {}


class TemplateError(Exception):
    pass


def _check_url(url: str) -> str:
    p = urlparse(url)
    if p.scheme != "https":
        raise TemplateError("Template links must use https.")
    if (p.hostname or "").lower() not in config.TEMPLATE_HOSTS:
        raise TemplateError(
            f"Host '{p.hostname}' is not allowed. Allowed: {', '.join(sorted(config.TEMPLATE_HOSTS))}."
        )
    return url


def _from_overleaf_html(page: str) -> str | None:
    for m in re.finditer(r"<pre[^>]*>(.*?)</pre>", page, re.S | re.I):
        text = html.unescape(re.sub(r"<[^>]+>", "", m.group(1)))
        if r"\documentclass" in text:
            return text.replace("\r\n", "\n").strip("\n") + "\n"
    return None


async def fetch_template(url: str) -> str:
    url = _check_url(url.strip())
    if url in _cache:
        return _cache[url]
    async with httpx.AsyncClient(follow_redirects=False, timeout=30, headers=_UA) as client:
        resp = None
        for _ in range(4):  # manual redirects so each hop is re-validated
            resp = await client.get(url)
            if resp.is_redirect:
                url = _check_url(str(resp.next_request.url) if resp.next_request else resp.headers["location"])
                continue
            break
        assert resp is not None
        if resp.status_code != 200:
            raise TemplateError(f"Could not fetch template (HTTP {resp.status_code}).")
        text = resp.text
    if r"\documentclass" in text[:5000] and "<html" not in text[:500].lower():
        tex = text
    else:
        tex = _from_overleaf_html(text)
        if tex is None:
            raise TemplateError(
                "No LaTeX source found on that page. Use an Overleaf gallery template link "
                "(…/latex/templates/<name>/<id>) or a raw .tex URL."
            )
    if len(tex) > 400_000:
        raise TemplateError("Template is too large.")
    _cache[url] = tex
    if len(_cache) > 64:
        _cache.pop(next(iter(_cache)))
    return tex
