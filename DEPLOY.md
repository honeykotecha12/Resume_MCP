# Deployment guide

Deploys the Resume Builder MCP server (`app/`) so Claude and Codex can reach it at `https://<your-domain>/mcp`.
The server is stateless: no database, nothing to back up. Your code is at
`https://github.com/honeykotecha12/Resume_MCP` (branch `main`).

## 0. Before you start

- A Render account (free plan works) linked to GitHub, with access to the `Resume_MCP` repo.
- Optional: a domain you control (otherwise use the free `https://resume-mcp.onrender.com`-style URL Render gives you).
- Your Overleaf account email(s), used to lock the server to you.
- Chrome/Edge/Brave for the sign-in extension.

Security: the Overleaf session this server handles can act as you on Overleaf. Run your own copy and always set `ALLOWED_EMAILS`.

## 1. Test locally (recommended, 2 minutes)

```powershell
python -m venv .venv; .\.venv\Scripts\pip install -r requirements.txt pytest
python -m pytest tests -q
python tests/e2e_local.py          # full OAuth + tools flow against a fake Overleaf
```

Optional Docker check (same image Render builds):
```powershell
docker build -t resume-mcp .
docker run --rm -p 8000:8000 -e AUTH_DISABLED=1 resume-mcp
# open http://localhost:8000/health
```

## 2. Push the code

Already done once. For later changes:
```bash
git add -A && git commit -m "message" && git push
```
Render redeploys automatically on push (`autoDeploy: true`).

Note: your commit email was set as `honeykotecha02gmail.com` (missing `@`). Fix it with
`git config --local user.email "honeykotecha02@gmail.com"` (use your real address).

## 3. Create the service on Render

1. Render dashboard -> **New -> Blueprint** -> select the `Resume_MCP` repo. Render reads `render.yaml`
   (Docker runtime, free plan, health check `/health`).
2. When prompted for environment variables, set:

   | Variable | Value |
   |---|---|
   | `APP_SECRET` | Generated automatically. Don't change it later: changing it signs everyone out and breaks all old links. |
   | `PUBLIC_BASE_URL` | Final public URL, **no trailing slash**: `https://resume.yourdomain.com`, or the Render URL if no custom domain. |
   | `ALLOWED_EMAILS` | Your Overleaf email(s), comma separated. Strongly recommended. |

   Optional: `TEMPLATE_HOSTS`, `COMPILE_TIMEOUT` (default 180), `OVERLEAF_BASE_URL`. Never set `AUTH_DISABLED` in production.
3. Click **Apply**. The first build takes several minutes (it installs Tectonic and pre-downloads LaTeX packages).
4. If you didn't know the URL beforehand: after the first deploy copy the `*.onrender.com` URL, set `PUBLIC_BASE_URL` to it
   (Environment tab), and let it redeploy.

## 4. Custom domain (optional)

1. Render -> service -> **Settings -> Custom Domains -> Add** `resume.yourdomain.com`.
2. At your registrar add the CNAME record Render shows. Wait for the certificate to show **Verified**.
3. Set `PUBLIC_BASE_URL=https://resume.yourdomain.com` and redeploy.

## 5. Keep it awake (free plan)

Free services sleep after ~15 minutes idle, and the first request then takes ~30-60 s.
Create a free monitor (UptimeRobot or cron-job.org) hitting `https://<your-domain>/health` every 10 minutes.

## 6. Verify the deployment

```powershell
curl https://<your-domain>/health      # expect an OK response
```
Check the **Logs** tab for startup errors. The common one is `APP_SECRET must be set`.

## 7. Install the Overleaf sign-in extension

1. `chrome://extensions` -> enable **Developer mode** -> **Load unpacked** -> select the `extension` folder.
2. Click the extension icon, enter your server address (`https://<your-domain>`) and save.

## 8. Connect your assistant

**Claude (claude.ai / Desktop):** Settings -> Connectors -> **Add custom connector** -> `https://<your-domain>/mcp`.
A "Sign in with Overleaf" tab opens; sign in at overleaf.com, return to that tab, click the extension icon -> **Connect**.

**Claude Code:**
```
claude mcp add --transport http resume-builder https://<your-domain>/mcp
```
then `/mcp` -> authenticate `resume-builder`.

**Codex (CLI / app / IDE):**
```
codex mcp add resume_builder --url https://<your-domain>/mcp
codex mcp login resume_builder
```
or in `~/.codex/config.toml`:
```toml
[mcp_servers.resume_builder]
url = "https://<your-domain>/mcp"
```

Then install the skills (see `resume-skills-plugin/README.md`).

## 9. First real test

Ask: "list my Overleaf projects". Then read a project, then edit a throwaway project before touching your real resume.
If listing or editing fails with "site layout may have changed", Overleaf changed its site and the parser in
`app/overleaf.py` needs adjusting.

## Operations

| Task | How |
|---|---|
| Update | `git push`; Render redeploys. |
| Revoke every session and link | Rotate `APP_SECRET` in Render. |
| Session expired (every few days) | Reconnect the connector and use the extension again. |
| Tokens | Not individually revocable; access tokens last 1 hour, refresh 30 days. |
| Slow first compile | Free plan has 0.1 CPU; the first compile after a deploy is slower. |
| Other hosts | Any Docker host works (Fly.io, Railway, a VPS). Set the same env vars, expose port `8000` (`PORT` is honoured), serve over HTTPS, health check `/health`. |

## Troubleshooting

| Symptom | Cause / fix |
|---|---|
| Deploy fails: `APP_SECRET must be set` | Env var missing; add it. |
| Sign-in redirects to wrong host | `PUBLIC_BASE_URL` wrong or has a trailing slash. |
| "Not allowed" at sign-in | Your Overleaf email isn't in `ALLOWED_EMAILS`. |
| Connector times out on first use | Service was asleep; retry or add the keep-awake monitor. |
| Build fails fetching Tectonic | Transient GitHub download failure; redeploy. Check `TECTONIC_VERSION` in the `Dockerfile`. |
| Template import blocked | Host not in `TEMPLATE_HOSTS`. |
