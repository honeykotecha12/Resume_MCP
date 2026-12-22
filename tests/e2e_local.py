"""End-to-end check: OAuth sign-in with an Overleaf cookie + tools, against a FAKE Overleaf.

Run from the repo root:  python tests/e2e_local.py
The fake mimics the endpoints/markup the client assumes; it cannot prove real Overleaf behaves the same.
"""

import base64
import hashlib
import html
import io
import json
import os
import re
import secrets
import subprocess
import sys
import time
import zipfile
from urllib.parse import parse_qs, urlparse

import httpx
import uvicorn
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse, RedirectResponse, Response
from starlette.routing import Route

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GOOD = "overleaf_session2=good-session-value"
PID = "5f1e2d3c4b5a69788776655a"
state = {"main.tex": "\\documentclass{article}\n\\begin{document}\nold\n\\end{document}\n"}


# ---------------------------------------------------------------- fake Overleaf
def meta(name, value, json_=False):
    return f'<meta name="{name}" {"data-type=json " if json_ else ""}content="{html.escape(json.dumps(value) if json_ else value, quote=True)}">'


def authed(req: Request) -> bool:
    return GOOD in req.headers.get("cookie", "")


async def dash(req):
    if not authed(req):
        return RedirectResponse("/login", 302)
    projects = {"totalSize": 2, "projects": [
        {"id": PID, "name": "My Resume", "lastUpdated": "2026-10-20T10:00:00Z"},
        {"id": "a" * 24, "name": "Thesis", "lastUpdated": "2026-09-01T10:00:00Z", "archived": True},
    ]}
    user = {"id": "u1", "email": "honey@example.com", "first_name": "Honey", "last_name": "K"}
    return Response("<html><head>" + meta("ol-user", user, True) + meta("ol-prefetchedProjectsBlob", projects, True) + "</head></html>", media_type="text/html")


async def project_page(req):
    if not authed(req):
        return RedirectResponse("/login", 302)
    tree = [{"_id": "rootfolder1", "name": "rootFolder", "folders": [{"_id": "figs1", "name": "figures", "folders": []}]}]
    return Response("<html><head>" + meta("ol-csrfToken", "csrf-123") + meta("ol-rootFolder", tree, True) + "</head></html>", media_type="text/html")


async def download(req):
    if not authed(req):
        return RedirectResponse("/login", 302)
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for n, c in state.items():
            z.writestr(n, c)
    return Response(buf.getvalue(), media_type="application/zip")


async def upload(req):
    if not authed(req):
        return RedirectResponse("/login", 302)
    if req.headers.get("x-csrf-token") != "csrf-123" or req.query_params.get("folder_id") != "rootfolder1":
        return JSONResponse({"success": False}, status_code=403)
    form = await req.form()
    f = form["qqfile"]
    state[form["name"]] = (await f.read()).decode()
    return JSONResponse({"success": True})


async def dump(req):
    return JSONResponse(state)


fake = Starlette(routes=[
    Route("/project", dash),
    Route("/project/{pid}", project_page),
    Route("/project/{pid}/download/zip", download),
    Route("/Project/{pid}/upload", upload, methods=["POST"]),
    Route("/_state", dump),
    Route("/login", lambda r: PlainTextResponse("login")),
])

# ---------------------------------------------------------------- run both servers
FAKE_PORT, APP_PORT = 9100, 8000
BASE = f"http://localhost:{APP_PORT}"


def main():
    env = {**os.environ, "PUBLIC_BASE_URL": BASE, "APP_SECRET": "x" * 40, "OVERLEAF_BASE_URL": f"http://localhost:{FAKE_PORT}",
           "PYTHONPATH": ROOT, "PORT": str(APP_PORT), "ALLOWED_EMAILS": "honey@example.com"}
    env.pop("AUTH_DISABLED", None)
    srv = subprocess.Popen([sys.executable, "-m", "app"], cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    import threading
    threading.Thread(target=lambda: uvicorn.run(fake, port=FAKE_PORT, log_level="error"), daemon=True).start()
    try:
        for _ in range(40):
            try:
                httpx.get(BASE + "/health", timeout=1)
                httpx.get(f"http://localhost:{FAKE_PORT}/_state", timeout=1)
                break
            except Exception:
                time.sleep(0.5)
        run()
    finally:
        srv.terminate()


def run():
    c = httpx.Client(base_url=BASE, follow_redirects=False, timeout=120)
    REDIRECT = "http://localhost:53682/callback"

    def rpc(token, method, params=None, id_=1):
        r = c.post("/mcp", headers={"Authorization": f"Bearer {token}", "Accept": "application/json, text/event-stream"},
                   json={"jsonrpc": "2.0", "id": id_, "method": method, "params": params or {}})
        r.raise_for_status()
        txt = r.text
        if "data:" in txt:
            txt = next(l[5:].strip() for l in txt.splitlines() if l.startswith("data:"))
        return json.loads(txt)

    def check(label, cond, extra=""):
        print(("PASS" if cond else "FAIL"), label, extra)
        if not cond:
            raise SystemExit(1)

    r = c.post("/mcp", json={"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, headers={"Accept": "application/json, text/event-stream"})
    check("unauthenticated /mcp rejected", r.status_code == 401)

    reg = c.post("/register", json={"client_name": "e2e", "redirect_uris": [REDIRECT], "token_endpoint_auth_method": "none"})
    check("client registration", reg.status_code == 201)
    cid = reg.json()["client_id"]
    check("evil redirect refused", c.post("/register", json={"client_name": "x", "redirect_uris": ["https://evil.example/cb"], "token_endpoint_auth_method": "none"}).status_code == 400)

    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    a = c.get("/authorize", params={"response_type": "code", "client_id": cid, "redirect_uri": REDIRECT, "code_challenge": challenge,
                                    "code_challenge_method": "S256", "state": "xyz", "scope": "resume"})
    page = c.get(a.headers["location"])
    check("sign-in page has extension marker", 'name="resume-connector-login"' in page.text)
    ticket = re.search(r'name="t" value="([^"]+)"', page.text).group(1)

    bad = c.post("/login", data={"t": ticket, "cookie": "overleaf_session2=wrong"})
    check("invalid Overleaf session rejected", bad.status_code == 200 and "did not accept" in bad.text)
    ok = c.post("/login", data={"t": ticket, "cookie": GOOD})
    check("valid Overleaf session accepted", ok.status_code == 303)
    q = parse_qs(urlparse(ok.headers["location"]).query)
    check("state echoed; cookie not visible in code", q["state"] == ["xyz"] and "good-session-value" not in q["code"][0])

    tok = c.post("/token", data={"grant_type": "authorization_code", "code": q["code"][0], "redirect_uri": REDIRECT, "client_id": cid, "code_verifier": verifier})
    check("token exchange", tok.status_code == 200)
    check("cookie not visible in access token", "good-session-value" not in tok.json()["access_token"])
    ref = c.post("/token", data={"grant_type": "refresh_token", "refresh_token": tok.json()["refresh_token"], "client_id": cid})
    check("refresh", ref.status_code == 200)
    access = ref.json()["access_token"]

    rpc(access, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "e2e", "version": "0"}})

    def call(name, args, id_):
        res = rpc(access, "tools/call", {"name": name, "arguments": args}, id_)["result"]
        return json.loads(res["content"][0]["text"])

    lp = call("overleaf_list_projects", {}, 2)
    check("list_projects hides archived", lp.get("count") == 1 and lp["projects"][0]["name"] == "My Resume", str(lp)[:120])
    gp = call("overleaf_get_project", {"project": f"https://www.overleaf.com/project/{PID}"}, 3)
    check("get_project returns main.tex", gp.get("path") == "main.tex" and "old" in gp.get("content", ""), str(gp)[:100])

    new = "\\documentclass{article}\n\\begin{document}\nnew content\n\\end{document}\n"
    up = call("overleaf_update_file", {"project": PID, "path": "main.tex", "content": new,
                                       "expected_old_sha256": hashlib.sha256(state["main.tex"].encode()).hexdigest()}, 4)
    check("update_file", up.get("updated") is True and state["main.tex"] == new, str(up)[:100])
    stale = call("overleaf_update_file", {"project": PID, "path": "main.tex", "content": new, "expected_old_sha256": "0" * 64}, 5)
    check("stale-write guard", stale.get("updated") is False)
    broken = call("overleaf_update_file", {"project": PID, "path": "main.tex", "content": "\\documentclass{a}\\begin{document}\\begin{itemize}\\end{document}"}, 6)
    check("lint blocks broken upload", broken.get("updated") is False and state["main.tex"] == new)
    sub = call("overleaf_update_file", {"project": PID, "path": "figures/x.txt", "content": "hi"}, 7)
    check("subfolder path rejected when folder id mismatches (fake only knows root)", sub.get("updated") is False)
    print("\nALL CHECKS PASSED")


if __name__ == "__main__":
    main()
