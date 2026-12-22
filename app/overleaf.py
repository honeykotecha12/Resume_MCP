"""Overleaf integration.

* open_in_overleaf_url: official "Open in Overleaf" API, creates a NEW project. Works on free plans.
* OverleafClient: reads/updates an EXISTING project through Overleaf's web endpoints using your
  logged-in session cookie. This is unofficial (the same endpoints the website uses), works on
  free plans, and can break if Overleaf changes its site. The cookie is a secret: it grants full
  access to your account.
"""

from __future__ import annotations

import html
import io
import json
import re
import zipfile
from urllib.parse import quote

import httpx

from . import config


_UA = "Mozilla/5.0 (resume-mcp)"


class OverleafError(Exception):
    pass


def open_in_overleaf_url(tex_link: str, engine: str = "pdflatex") -> str:
    """Link that makes Overleaf download `tex_link` and open it as a new project."""
    return (
        "https://www.overleaf.com/docs?snip_uri="
        + quote(tex_link, safe="")
        + "&snip_name=main.tex&main_document=main.tex&engine="
        + engine
    )


def parse_project_id(value: str) -> str:
    m = re.search(r"([0-9a-f]{24})", value or "")
    if not m:
        raise OverleafError("Could not find a 24-character project ID. Pass the project URL or ID.")
    return m.group(1)


def normalize_cookie(raw: str) -> str:
    """Accept 'value', 'overleaf_session2=value' or a full Cookie header; return a safe Cookie header."""
    raw = (raw or "").strip().strip('"')
    if not raw:
        raise OverleafError("No session received. Make sure you are signed in to Overleaf.")
    if len(raw) > 4000 or re.search(r"[\r\n]", raw):
        raise OverleafError("That does not look like an Overleaf session cookie.")
    if "=" not in raw:
        if re.search(r"\s", raw):
            raise OverleafError("That does not look like an Overleaf session cookie.")
        raw = f"overleaf_session2={raw}"
    return raw


def cookie_from_token(claims: dict | None) -> str:
    """The signed-in user's Overleaf cookie (from their connector token), or the local-dev fallback."""
    raw = (claims or {}).get("ol") or config.OVERLEAF_COOKIE_DEFAULT
    if not raw:
        raise OverleafError("Not signed in to Overleaf. Disconnect and reconnect the connector.")
    return normalize_cookie(raw)


async def whoami(cookie: str) -> dict:
    """Verify the cookie against Overleaf. Returns {'email':..., 'name':...} (best effort)."""
    async with httpx.AsyncClient(
        headers={"Cookie": cookie, "User-Agent": _UA}, timeout=30, follow_redirects=False
    ) as c:
        try:
            r = await c.get(f"{config.OVERLEAF_BASE}/project")
        except httpx.HTTPError as exc:
            raise OverleafError(f"Could not reach Overleaf: {exc.__class__.__name__}") from exc
    if r.status_code != 200:
        raise OverleafError("Overleaf did not accept that session. Sign in to Overleaf and try again.")
    info: dict = {}
    user = _meta(r.text, "ol-user")
    if user:
        try:
            u = json.loads(user)
            info["email"] = u.get("email")
            info["name"] = " ".join(x for x in (u.get("first_name"), u.get("last_name")) if x) or None
        except ValueError:
            pass
    info.setdefault("email", _meta(r.text, "ol-user_email"))
    return info


async def list_projects(cookie: str) -> list[dict]:
    """Projects on the user's dashboard (best effort; parses the page's embedded data)."""
    async with httpx.AsyncClient(
        headers={"Cookie": cookie, "User-Agent": _UA}, timeout=30, follow_redirects=False
    ) as c:
        r = await c.get(f"{config.OVERLEAF_BASE}/project")
    OverleafClient._check(r, "listing projects")
    blob = _meta(r.text, "ol-prefetchedProjectsBlob")
    if not blob:
        raise OverleafError("Could not find the project list on Overleaf's page (site layout may have changed).")
    data = json.loads(blob)
    return [
        {
            "id": p.get("id") or p.get("_id"),
            "name": p.get("name"),
            "last_updated": p.get("lastUpdated"),
            "archived": bool(p.get("archived")),
            "trashed": bool(p.get("trashed")),
        }
        for p in data.get("projects", [])
    ]


def _meta(page: str, name: str) -> str | None:
    m = re.search(r'<meta\s+name="%s"[^>]*?content="([^"]*)"' % re.escape(name), page)
    return html.unescape(m.group(1)) if m else None


def _find_folder(tree: list[dict], parts: list[str]) -> str | None:
    node = tree[0]
    for part in parts:
        nxt = next((f for f in node.get("folders", []) if f.get("name") == part), None)
        if nxt is None:
            return None
        node = nxt
    return node.get("_id")


class OverleafClient:
    def __init__(self, cookie: str):
        self._headers = {"Cookie": cookie, "User-Agent": "Mozilla/5.0 (resume-mcp)"}
        self.base = config.OVERLEAF_BASE

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(headers=self._headers, timeout=60, follow_redirects=False)

    @staticmethod
    def _check(resp: httpx.Response, what: str):
        if resp.status_code in (301, 302, 303) and "/login" in resp.headers.get("location", ""):
            raise OverleafError("Overleaf session cookie is expired or invalid. Log in again and refresh it.")
        if resp.status_code in (401, 403):
            raise OverleafError(f"Overleaf refused {what} (HTTP {resp.status_code}); cookie expired or no access.")
        if resp.status_code == 404:
            raise OverleafError(f"{what}: project not found (HTTP 404). Check the project ID.")
        if resp.status_code >= 400:
            raise OverleafError(f"{what} failed (HTTP {resp.status_code}).")

    async def download_project(self, project_id: str) -> dict[str, bytes]:
        async with self._client() as c:
            r = await c.get(f"{self.base}/project/{project_id}/download/zip")
            self._check(r, "download")
            if r.headers.get("content-type", "").split(";")[0] != "application/zip":
                raise OverleafError("Overleaf did not return a zip (session may be invalid).")
            zf = zipfile.ZipFile(io.BytesIO(r.content))
            return {n: zf.read(n) for n in zf.namelist() if not n.endswith("/")}

    async def upload_file(self, project_id: str, path: str, data: bytes) -> None:
        path = path.strip("/")
        if ".." in path.split("/"):
            raise OverleafError("Invalid path.")
        *dirs, name = path.split("/")
        async with self._client() as c:
            page = await c.get(f"{self.base}/project/{project_id}")
            self._check(page, "opening project")
            csrf = _meta(page.text, "ol-csrfToken")
            if not csrf:
                raise OverleafError("Could not read Overleaf's CSRF token (site layout may have changed).")
            raw_tree = _meta(page.text, "ol-rootFolder")
            tree = None
            if raw_tree:
                tree = json.loads(raw_tree)
            else:
                proj = _meta(page.text, "ol-project")
                if proj:
                    tree = json.loads(proj).get("rootFolder")
            if not tree:
                raise OverleafError("Could not find the project's folder tree (site layout may have changed).")
            folder_id = _find_folder(tree, dirs)
            if folder_id is None:
                raise OverleafError(f"Folder '{'/'.join(dirs)}' does not exist in the project.")
            r = await c.post(
                f"{self.base}/Project/{project_id}/upload",
                params={"folder_id": folder_id},
                headers={"X-CSRF-Token": csrf},
                data={"name": name, "relativePath": "null", "type": "text/plain"},
                files={"qqfile": (name, data, "text/plain")},
            )
            self._check(r, "upload")
            try:
                ok = r.json().get("success")
            except Exception:
                ok = False
            if not ok:
                raise OverleafError(f"Overleaf rejected the upload: {r.text[:200]}")
