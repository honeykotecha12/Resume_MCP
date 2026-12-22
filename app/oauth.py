"""Stateless OAuth 2.1 authorization server: "sign in with Overleaf" via the browser extension.

Overleaf has no OAuth for third-party apps, so the user's Overleaf session cookie is the credential.
The sign-in page receives it (from the extension, or pasted), verifies it against Overleaf, and seals
it (Fernet: encrypted + authenticated) inside the authorization code / access token / refresh token.
Nothing is stored on the server. Rotating APP_SECRET invalidates every token.
"""

from __future__ import annotations

import base64
import hashlib
import html
import json
import time
from urllib.parse import urlencode, urlparse

from cryptography.fernet import Fernet, InvalidToken
from itsdangerous import BadSignature, URLSafeTimedSerializer
from pydantic import AnyUrl
from starlette.requests import Request
from starlette.responses import HTMLResponse, RedirectResponse, Response

from mcp.server.auth.provider import (
    AccessToken,
    AuthorizationCode,
    AuthorizationParams,
    RefreshToken,
    TokenError,
)
from mcp.shared.auth import OAuthClientInformationFull, OAuthToken

from . import config
from .overleaf import OverleafError, normalize_cookie, whoami

ACCESS_TTL = 3600
REFRESH_TTL = 60 * 60 * 24 * 30
CODE_TTL = 300
TICKET_TTL = 900
SCOPE = "resume"

_ALLOWED_HTTPS = {"claude.ai", "claude.com", "www.claude.ai", "www.claude.com"}


def redirect_allowed(uri: str) -> bool:
    p = urlparse(uri)
    host = (p.hostname or "").lower()
    if p.scheme == "https" and host in _ALLOWED_HTTPS:
        return True
    return p.scheme == "http" and host in {"localhost", "127.0.0.1", "::1"}


class StatelessClient(OAuthClientInformationFull):
    def validate_redirect_uri(self, redirect_uri: AnyUrl | None) -> AnyUrl:
        if redirect_uri is None or not redirect_allowed(str(redirect_uri)):
            from mcp.shared.auth import InvalidRedirectUriError

            raise InvalidRedirectUriError(f"Redirect URI '{redirect_uri}' is not allowed")
        return redirect_uri


class CookieAuthCode(AuthorizationCode):
    cookie: str = ""


class CookieRefreshToken(RefreshToken):
    cookie: str = ""


def _fernet() -> Fernet:
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(b"enc|" + config.SECRET.encode()).digest()))


def seal(data: dict) -> str:
    return _fernet().encrypt(json.dumps(data, separators=(",", ":")).encode()).decode()


def unseal(token: str, ttl: int) -> dict | None:
    try:
        return json.loads(_fernet().decrypt(token.encode(), ttl=ttl))
    except (InvalidToken, ValueError):
        return None


def label_for(cookie: str, info: dict) -> str:
    return info.get("email") or "overleaf-" + hashlib.sha256(cookie.encode()).hexdigest()[:10]


class StatelessProvider:
    def __init__(self):
        self._ticket = URLSafeTimedSerializer(config.SECRET, salt="login-ticket")

    async def get_client(self, client_id: str) -> OAuthClientInformationFull | None:
        return StatelessClient(
            client_id=client_id,
            redirect_uris=None,
            token_endpoint_auth_method="none",
            grant_types=["authorization_code", "refresh_token"],
            response_types=["code"],
            scope=SCOPE,
        )

    async def register_client(self, client_info: OAuthClientInformationFull) -> None:
        from mcp.server.auth.provider import RegistrationError

        for uri in client_info.redirect_uris or []:
            if not redirect_allowed(str(uri)):
                raise RegistrationError("invalid_redirect_uri", f"Redirect URI not allowed: {uri}")

    async def authorize(self, client: OAuthClientInformationFull, params: AuthorizationParams) -> str:
        ticket = self._ticket.dumps(
            {
                "cid": client.client_id,
                "state": params.state,
                "scopes": params.scopes or [SCOPE],
                "cc": params.code_challenge,
                "ru": str(params.redirect_uri),
                "rue": params.redirect_uri_provided_explicitly,
                "res": params.resource,
            }
        )
        return f"{config.BASE_URL}/login?{urlencode({'t': ticket})}"

    # -- used by the sign-in page
    def read_ticket(self, ticket: str) -> dict | None:
        try:
            return self._ticket.loads(ticket, max_age=TICKET_TTL)
        except BadSignature:
            return None

    def issue_redirect(self, ticket: dict, cookie: str, label: str) -> str:
        code = seal({**ticket, "cookie": cookie, "label": label})
        q = {"code": code}
        if ticket.get("state"):
            q["state"] = ticket["state"]
        sep = "&" if "?" in ticket["ru"] else "?"
        return ticket["ru"] + sep + urlencode(q)

    # -- OAuth endpoints
    async def load_authorization_code(self, client, authorization_code: str) -> AuthorizationCode | None:
        d = unseal(authorization_code, CODE_TTL)
        if not d or d["cid"] != client.client_id:
            return None
        return CookieAuthCode(
            code=authorization_code,
            scopes=d["scopes"],
            expires_at=time.time() + CODE_TTL,
            client_id=d["cid"],
            code_challenge=d["cc"],
            redirect_uri=AnyUrl(d["ru"]),
            redirect_uri_provided_explicitly=d["rue"],
            resource=d.get("res"),
            subject=d["label"],
            cookie=d["cookie"],
        )

    def _tokens(self, client_id: str, cookie: str, label: str, scopes: list[str]) -> OAuthToken:
        payload = {"cid": client_id, "cookie": cookie, "label": label, "scopes": scopes}
        return OAuthToken(
            access_token=seal({**payload, "k": "a"}),
            token_type="Bearer",
            expires_in=ACCESS_TTL,
            refresh_token=seal({**payload, "k": "r"}),
            scope=" ".join(scopes),
        )

    async def exchange_authorization_code(self, client, authorization_code: AuthorizationCode) -> OAuthToken:
        assert isinstance(authorization_code, CookieAuthCode)
        return self._tokens(client.client_id, authorization_code.cookie, authorization_code.subject or "", authorization_code.scopes)

    async def load_refresh_token(self, client, refresh_token: str) -> RefreshToken | None:
        d = unseal(refresh_token, REFRESH_TTL)
        if not d or d.get("k") != "r" or d["cid"] != client.client_id:
            return None
        return CookieRefreshToken(
            token=refresh_token,
            client_id=d["cid"],
            scopes=d["scopes"],
            expires_at=int(time.time()) + REFRESH_TTL,
            subject=d["label"],
            cookie=d["cookie"],
        )

    async def exchange_refresh_token(self, client, refresh_token: RefreshToken, scopes: list[str]) -> OAuthToken:
        assert isinstance(refresh_token, CookieRefreshToken)
        if scopes and not set(scopes) <= set(refresh_token.scopes):
            raise TokenError("invalid_scope", "Requested scope exceeds the original grant.")
        return self._tokens(client.client_id, refresh_token.cookie, refresh_token.subject or "", scopes or refresh_token.scopes)

    async def load_access_token(self, token: str) -> AccessToken | None:
        d = unseal(token, ACCESS_TTL)
        if not d or d.get("k") != "a":
            return None
        return AccessToken(
            token=token,
            client_id=d["cid"],
            scopes=d["scopes"],
            expires_at=int(time.time()) + ACCESS_TTL,
            subject=d["label"],
            claims={"ol": d["cookie"]},
        )

    async def revoke_token(self, token) -> None:
        return None


# ---- sign-in page ------------------------------------------------------------

_PAGE = """<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="resume-connector-login" content="1">
<title>Sign in with Overleaf</title>
<style>body{{font-family:system-ui,sans-serif;background:#f4f5f7;display:grid;place-items:center;min-height:100vh;margin:0}}
main{{background:#fff;padding:2rem;border-radius:12px;box-shadow:0 2px 12px #0002;width:min(94vw,460px)}}
h1{{font-size:1.2rem;margin:0 0 .5rem}}ol{{padding-left:1.2rem;line-height:1.6}}
a.btn,button{{display:inline-block;padding:.6rem 1rem;border:0;border-radius:6px;background:#138a07;color:#fff;font-size:1rem;cursor:pointer;text-decoration:none}}
textarea{{width:100%;box-sizing:border-box;padding:.5rem;border:1px solid #ccc;border-radius:6px;font-family:monospace}}
details{{margin-top:1rem;font-size:.9rem}}.err{{color:#b00020;margin:.6rem 0}}.ok{{color:#138a07}}small{{color:#666}}</style></head><body><main>
<h1>Sign in with Overleaf</h1>{error}
<ol>
<li><a class="btn" href="{overleaf}/login" target="_blank" rel="noopener">Open Overleaf</a> and sign in (skip if already signed in).</li>
<li>Come back to this tab and click the <b>Resume Connector</b> extension icon, then <b>Connect</b>.</li>
</ol>
<p id="status"><small>Waiting for the extension&hellip;</small></p>
<form id="f" method="post" action="/login"><input type="hidden" name="t" value="{ticket}">
<input type="hidden" name="cookie" id="cookie">
<details><summary>No extension? Paste the cookie manually</summary>
<p><small>DevTools &rarr; Application &rarr; Cookies &rarr; {overleaf} &rarr; copy the value of <code>overleaf_session2</code>.</small></p>
<textarea id="manual" rows="3" placeholder="overleaf_session2 value"></textarea><p><button type="button" id="go">Connect</button></p></details></form>
<p><small>The session is sealed into your Claude connection token. This server stores nothing, and it can act as you on Overleaf, so only connect a server you trust.</small></p>
<script>
const f=document.getElementById('f');
window.addEventListener('overleaf-session',e=>{{document.getElementById('status').innerHTML='<span class="ok">Session received, connecting&hellip;</span>';document.getElementById('cookie').value=e.detail;f.submit();}});
document.getElementById('go').onclick=()=>{{const v=document.getElementById('manual').value.trim();if(v){{document.getElementById('cookie').value=v;f.submit();}}}};
</script></main></body></html>"""

_hits: dict[str, list[float]] = {}


def _rate_limited(ip: str) -> bool:
    now = time.time()
    recent = [t for t in _hits.get(ip, []) if now - t < 600]
    recent.append(now)
    _hits[ip] = recent
    return len(recent) > 20


def _render(ticket: str, error: str = "") -> HTMLResponse:
    err = f'<div class="err">{html.escape(error)}</div>' if error else ""
    return HTMLResponse(_PAGE.format(ticket=html.escape(ticket), error=err, overleaf=html.escape(config.OVERLEAF_BASE)))


def register_login_routes(server, provider: StatelessProvider):
    @server.custom_route("/login", methods=["GET"])
    async def login_get(request: Request) -> Response:
        t = request.query_params.get("t", "")
        if provider.read_ticket(t) is None:
            return HTMLResponse("Sign-in link expired. Go back to Claude and reconnect.", status_code=400)
        return _render(t)

    @server.custom_route("/login", methods=["POST"])
    async def login_post(request: Request) -> Response:
        form = await request.form()
        t = str(form.get("t", ""))
        ticket = provider.read_ticket(t)
        if ticket is None:
            return HTMLResponse("Sign-in link expired. Go back to Claude and reconnect.", status_code=400)
        ip = request.headers.get("x-forwarded-for", request.client.host if request.client else "?").split(",")[0].strip()
        if _rate_limited(ip):
            return HTMLResponse("Too many attempts. Try again in a few minutes.", status_code=429)
        try:
            cookie = normalize_cookie(str(form.get("cookie", "")))
            info = await whoami(cookie)
        except OverleafError as exc:
            return _render(t, str(exc))
        label = label_for(cookie, info)
        if config.ALLOWED_EMAILS and (info.get("email") or "").lower() not in config.ALLOWED_EMAILS:
            return _render(t, "This Overleaf account is not allowed to use this server.")
        return RedirectResponse(provider.issue_redirect(ticket, cookie, label), status_code=303)
