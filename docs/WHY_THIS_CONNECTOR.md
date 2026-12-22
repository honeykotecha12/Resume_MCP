# Why a Resume Builder connector? (and why it needs a browser extension)

A plain-language explainer for anyone asking: "Can't the AI just use my browser? Why build this?"

## 1. What this project is

Two parts that work together or separately:

| Part | What it is | Needs a server? |
|---|---|---|
| **Resume Skills plugin** | Instructions that teach an AI (Claude, Codex, ChatGPT) how a senior hiring manager writes, tailors and reviews resumes. | No. Just text files. |
| **Resume Builder connector** (MCP server) | Tools the AI can call: build, lint and score a LaTeX resume, compile a PDF, and read or edit Overleaf projects. | Yes (a small web service). |

The skills make the AI write a better resume. The connector lets it build, check and save that resume for real.

## 2. The question: "Why not just let the AI control the browser?"

An AI with browser control can open Overleaf, click around and type. It works, but badly for this job.

| | Connector | AI driving a browser |
|---|---|---|
| **Speed** | Direct calls, seconds per action | Screenshot, click, type loops; minutes per edit |
| **Reliability** | Same tool, same result every time | Breaks on UI changes, popups, editor autosave and auto-indent |
| **Editing LaTeX** | Replaces a whole file, lints first, refuses to overwrite a changed file | Types into a web editor and can garble text or brackets |
| **Cost** | Few tokens | Many tokens (screenshots, page snapshots) |
| **Resume checks** | Lint, ATS keyword score, template import, PDF compile | None; the AI improvises |
| **Where it works** | Claude, Codex, ChatGPT, web and mobile; nothing runs on your PC | Only apps with a browser tool, while you sit at the computer |
| **Safety** | Scoped to Overleaf; locked to your email; nothing stored | The agent sees and acts on whatever is on your screen |

**Short version:** a browser agent is a person squinting at a screen. The connector is a direct line to the data.

## 3. The second question: "Why does it need a browser extension and permissions? Why not a normal login?"

Most services offer "Sign in with X" (OAuth). **Overleaf does not.** It has no OAuth and no public API for third-party apps.
Its only credential is the browser **session cookie**, which web pages (including our sign-in page) cannot read.

Options we ruled out:

- **Ask for the Overleaf password:** unsafe (we would store it), and Overleaf's login uses captcha and SSO, so it would break.
- **Redirect-and-approve flow:** impossible; Overleaf does not provide one.

So the only workable bridge is a tiny extension that, **only when you click Connect**, reads your Overleaf session cookie and
hands it to your own connector's sign-in page.

### What the extension is allowed to do

| Permission | Why |
|---|---|
| `cookies` + `overleaf.com` access | Read the Overleaf session cookie |
| `activeTab` + `scripting` | Pass it to the open sign-in tab |
| `storage` | Remember your server address |

Safeguards:
- Runs only when you click it. Makes no network requests of its own.
- Sends the cookie only to a tab whose address exactly matches the server address you saved.
- The server verifies the session with Overleaf, encrypts it inside your token, and **stores nothing** (no database, no password).
- Set `ALLOWED_EMAILS` so only your Overleaf account can sign in. Run your own copy; do not connect to a stranger's server.
- It is three small files (`manifest.json`, `popup.html`, `popup.js`); read them before loading.

## 4. Do I even need the connector?

| Your situation | Recommendation |
|---|---|
| Edit one resume a few times a year; fine with copy-paste | **Skills plugin only.** No server, no extension. |
| Want it to also click around Overleaf for you | Skills plugin + the AI's browser tool. Slower and fragile, but no setup. |
| Iterate on resumes often, tailor per job, want lint, ATS score and PDF output | **Connector.** |
| Want edits saved straight into existing Overleaf projects | **Connector with Overleaf sign-in** (the extension). |
| Want checks and builds but no cookie handling | **Connector without Overleaf sign-in.** Only `overleaf_*` tools need the session. (Requires making sign-in optional; not yet implemented.) |

## 5. What each tool needs

| Tool | Needs Overleaf session? |
|---|---|
| `build_resume`, `import_template`, `import_resume`, `lint_resume`, `ats_score`, `escape_latex`, `get_resume_guide` | No |
| `overleaf_list_projects`, `overleaf_get_project`, `overleaf_update_file` | Yes |

New projects never need your session: `build_resume` returns an official "Open in Overleaf" link.

## 6. Known limits (be honest with the audience)

- Overleaf project access uses unofficial website endpoints. It may break if Overleaf changes its site, and has not been verified against every account type.
- The Overleaf session expires after a few days; reconnect when it does.
- Tokens are stateless and cannot be revoked one by one; rotate `APP_SECRET` to revoke everything.
- Free hosting sleeps when idle; the first request can take up to a minute unless a keep-awake monitor is set.

## 7. One-minute pitch

> The skills teach the AI to write a hiring-manager-grade resume. The connector gives it hands: it can lint the LaTeX, score ATS
> keyword coverage, compile a PDF, and save edits directly into Overleaf, in seconds and the same way every time, from Claude,
> Codex or ChatGPT. Overleaf has no "Sign in with Overleaf", so a small, click-only extension passes your session to **your own**
> server, which stores nothing. If you only need text help, skip the connector and use the skills alone.

## 8. Where to look next

- Setup per tool: `resume-skills-plugin/README.md`
- Deployment: `DEPLOY.md`
- Server and tools: `README.md`
