# Resume Builder connector (Overleaf + Claude)

A remote MCP server that lets Claude build, check and edit LaTeX resumes and work with **all your
Overleaf projects**. You sign in with Overleaf (via a small browser extension); the server stores nothing.

## How sign-in works

Overleaf has no OAuth for third-party apps, so your Overleaf session is the credential:

1. In claude.ai, add the connector. A "Sign in with Overleaf" page opens.
2. Sign in at overleaf.com if you aren't already, then on the sign-in tab click the extension icon -> **Connect**.
3. The server verifies the session with Overleaf, seals it (encrypted) inside your Claude connection token, and
   discards it. No usernames, passwords or database.
4. Claude can now list, read and edit your projects. When the session expires (a few days), reconnect.

The session can act as you on Overleaf, so only connect a server you run yourself. Set `ALLOWED_EMAILS` so
nobody else can use your server. The extension only hands the session to the connector address you save in it.

## Install the extension (Chrome / Edge / Brave)

`chrome://extensions` -> turn on Developer mode -> **Load unpacked** -> pick the `extension` folder.
Click its icon once, type your connector address (e.g. `https://resume.yourdomain.com`), then use it on the sign-in tab.
It's three small files (`manifest.json`, `popup.html`, `popup.js`) - read them before loading.

## Tools

| Tool | What it does |
|---|---|
| `get_resume_guide` | Workflows and writing rules for Claude |
| `import_template(url)` | Pulls an Overleaf gallery template's source, its commands and example usages |
| `build_resume(template_url+body \| tex)` | Assembles, lints, compiles; returns `open_in_overleaf_url`, `pdf_url`, `tex_url`, page count. Raw LaTeX allowed |
| `import_resume(tex)` | Parses an existing resume into sections/entries/bullets + issues |
| `lint_resume(tex)` | Empty bullets/links, broken lists, bad escapes, weak/no-metric bullets, unbalanced braces |
| `ats_score(tex, job_description)` | Keyword coverage 0-100, matched and missing terms |
| `escape_latex(text)` | Escapes `& % $ # _ { } ~ ^ \` |
| `overleaf_list_projects(query?)` | Your projects (id, name, last updated) |
| `overleaf_get_project(project, path?)` | File list + text of a file (default: main `.tex`) |
| `overleaf_update_file(project, path, content, expected_old_sha256?)` | Replaces a file (lints first; optional stale-write guard) |
| prompt `tailor_resume` | Tailor your resume to a job description |

New projects: `build_resume` returns an official "Open in Overleaf" link that creates a new project.
Existing projects use Overleaf's website endpoints with your session (unofficial; may break if Overleaf changes
its site; **not yet verified against a live account** - see "First real test").

Full step-by-step deployment and connection guide: see [DEPLOY.md](DEPLOY.md). Short version:

## Deploy on Render (free) with your domain

1. Push this folder to a GitHub repo.
2. Render -> New -> Blueprint -> pick the repo (reads `render.yaml`). Set:
   * `PUBLIC_BASE_URL` = `https://resume.yourdomain.com` (no trailing slash)
   * `ALLOWED_EMAILS` = your Overleaf email(s)
   * `APP_SECRET` is generated automatically. Changing it signs everyone out and kills all old links.
3. Render -> Settings -> Custom Domains -> add `resume.yourdomain.com`; at your registrar add the CNAME it shows.
4. Keep it awake: point a free monitor (UptimeRobot / cron-job.org) at `https://resume.yourdomain.com/health` every 10 min.
5. claude.ai -> Settings -> Connectors -> Add custom connector -> `https://resume.yourdomain.com/mcp`, then sign in as above.

## First real test (needs your account)

After connecting, ask Claude: "list my Overleaf projects". If that works, try reading a project, then editing a
throwaway project before your real resume. If listing/editing fails with "site layout may have changed", send me the
error and I'll adjust the parser.

## Run locally

```powershell
python -m venv .venv; .\.venv\Scripts\pip install -r requirements.txt pytest
$env:AUTH_DISABLED="1"; $env:OVERLEAF_COOKIE="overleaf_session2=<value>"; python -m app   # no login, http://localhost:8000/mcp
python -m pytest tests -q
python tests/e2e_local.py        # full OAuth + tools flow against a fake Overleaf
```
Install [Tectonic](https://tectonic-typesetting.github.io) or pdflatex and put it on PATH to compile locally.

## Limits

* Links never expire (signed, self-contained). Rotate `APP_SECRET` to revoke all links and sessions.
* Server-side compile uses Tectonic as a preview check; Overleaf compiles with its own TeX Live.
* Free Render has 0.1 CPU: the first compile after a deploy is slower.
* Template import fetches only the main `.tex`; templates needing extra `.cls` files aren't supported.
* Tokens can't be revoked individually (stateless); they expire after 1 hour (refresh: 30 days).
