"""MCP server: build resumes from LaTeX templates, lint/score them, and open or edit them in Overleaf."""

from __future__ import annotations

import logging
from typing import Annotated

from pydantic import Field
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse, Response

from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.server.auth.settings import AuthSettings, ClientRegistrationOptions
from mcp.server.mcpserver import MCPServer

from . import config, latex_tools as lt, links
from .compile import compile_tex, engine_name
from .oauth import SCOPE, StatelessProvider, register_login_routes
from .overleaf import (
    OverleafClient,
    OverleafError,
    cookie_from_token,
    list_projects as ol_list_projects,
    open_in_overleaf_url,
    parse_project_id,
)
from .templates_fetch import TemplateError, fetch_template

log = logging.getLogger("resume-mcp")

GUIDE = """\
RESUME WORKFLOWS
1. From scratch with a template: import_template(url) -> read its commands and example usages ->
   write ONLY the document body using those commands -> build_resume(template_url=url, body=...).
   Raw LaTeX is always allowed: pass a complete document as `tex` to build_resume, or add your own
   \\newcommand definitions to the body when the template lacks something.
2. From an existing resume: import_resume(tex) to see its structure and problems, edit the LaTeX,
   then build_resume(tex=...).
3. Existing Overleaf project: overleaf_list_projects() to find it -> overleaf_get_project(project) ->
   edit -> build_resume(tex=...) to check it -> overleaf_update_file(...). If the Overleaf tools report
   the session expired, tell the user to reconnect the connector (re-run Sign in with Overleaf), or
   have them paste main.tex and use workflow 2 (the result opens as a NEW Overleaf project).
4. Always run build_resume (it lints and compiles). Fix every 'error' and 'warning', then share the
   open_in_overleaf link and pdf link with the user.

WRITING RULES
- One page for under ~10 years of experience. Reverse-chronological. No photo, no tables for layout.
- Bullet = strong past-tense action verb + what you did + measurable result (%, count, time, money).
  1-2 lines each. Never invent numbers or facts; ask the user when a metric is unknown.
- Mirror the job description's exact terms only where they are true for the user (use ats_score).
- Escape LaTeX specials in text: \\& \\% \\$ \\# \\_ . Keep the template's macros; do not leave empty
  \\resumeItem{} or \\href{} behind. Proofread spelling.
- Keep the PDF ATS-friendly: single column, standard section names, real text (no images of text).
"""

instructions = (
    "Tools for building and editing LaTeX resumes (Overleaf-compatible). Call get_resume_guide first "
    "in a new conversation."
)


def _build_server() -> tuple[MCPServer, StatelessProvider | None]:
    if config.AUTH_DISABLED:
        return MCPServer("resume-builder", instructions=instructions), None
    provider = StatelessProvider()
    server = MCPServer(
        "resume-builder",
        instructions=instructions,
        auth_server_provider=provider,
        auth=AuthSettings(
            issuer_url=config.BASE_URL,
            resource_server_url=f"{config.BASE_URL}/mcp",
            validate_token_resource=False,
            required_scopes=[SCOPE],
            client_registration_options=ClientRegistrationOptions(
                enabled=True, valid_scopes=[SCOPE], default_scopes=[SCOPE]
            ),
        ),
    )
    register_login_routes(server, provider)
    return server, provider


mcp, _provider = _build_server()


def _cookie() -> str:
    """The signed-in user's Overleaf session (sealed inside their connector token)."""
    tok = get_access_token()
    return cookie_from_token(tok.claims if tok else None)


# --------------------------------------------------------------------------
# Plain HTTP routes (health, signed file links)
# --------------------------------------------------------------------------


@mcp.custom_route("/health", methods=["GET"])
async def health(_: Request) -> Response:
    return JSONResponse({"status": "ok", "latex_engine": engine_name()})


@mcp.custom_route("/f/{token}/{name}", methods=["GET"])
async def serve_tex(request: Request) -> Response:
    tex = links.read_token("tex", request.path_params["token"])
    if tex is None:
        return PlainTextResponse("Invalid link.", status_code=404)
    return PlainTextResponse(tex, headers={"Cache-Control": "private, max-age=300"})


@mcp.custom_route("/p/{token}/{name}", methods=["GET"])
async def serve_pdf(request: Request) -> Response:
    tex = links.read_token("pdf", request.path_params["token"])
    if tex is None:
        return PlainTextResponse("Invalid link.", status_code=404)
    res = await compile_tex(tex)
    if not res.ok or res.pdf is None:
        return PlainTextResponse("Compilation failed:\n" + res.log, status_code=422)
    return Response(
        res.pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'inline; filename="resume.pdf"', "Cache-Control": "private, max-age=300"},
    )


# --------------------------------------------------------------------------
# Tools
# --------------------------------------------------------------------------


@mcp.tool()
def get_resume_guide() -> str:
    """Workflows and writing rules for building resumes with these tools. Read this first."""
    return GUIDE


@mcp.prompt()
def tailor_resume(job_description: str) -> str:
    """Tailor the user's resume to a job description."""
    return (
        GUIDE
        + "\nTASK: Tailor the user's resume to the job description below. Keep every claim truthful, "
        "reorder/reword bullets to surface relevant experience, run ats_score before and after, "
        "and build the result.\n\nJOB DESCRIPTION:\n"
        + job_description
    )


@mcp.tool()
def escape_latex(text: Annotated[str, Field(description="Plain text to make safe for LaTeX.")]) -> str:
    """Escape LaTeX special characters (& % $ # _ { } ~ ^ \\) in plain text."""
    return lt.escape_latex(text)


@mcp.tool()
async def import_template(
    url: Annotated[str, Field(description="Overleaf gallery template link or raw .tex URL (https).")],
) -> dict:
    """Fetch a LaTeX template from a link and describe how to use it.

    Returns the full source, its preamble, the custom commands it defines (with argument counts), and
    an example usage of each taken from the template's own body.
    """
    try:
        tex = await fetch_template(url)
    except TemplateError as exc:
        return {"error": str(exc)}
    parts = lt.split_document(tex)
    cmds = lt.list_commands(parts["preamble"])
    return {
        "source_url": url,
        "tex": tex,
        "preamble": parts["preamble"],
        "example_body": parts["body"],
        "commands": cmds,
        "example_usages": lt.sample_usages(parts["body"], cmds),
        "next_step": "Write a body using these commands, then call build_resume(template_url=url, body=...).",
    }


@mcp.tool()
def import_resume(tex: Annotated[str, Field(description="Full LaTeX source of an existing resume.")]) -> dict:
    """Parse an existing LaTeX resume into sections/entries/bullets and report problems."""
    return {"outline": lt.outline(tex), "issues": lt.lint(tex)}


@mcp.tool()
def lint_resume(tex: str) -> dict:
    """Check a resume's LaTeX for errors, empty bullets/links, weak bullets and typography slips."""
    issues = lt.lint(tex)
    return {"ok": not any(i["severity"] == "error" for i in issues), "issues": issues}


@mcp.tool()
def ats_score(
    tex: Annotated[str, Field(description="Resume LaTeX source.")],
    job_description: Annotated[str, Field(description="Job description text.")],
) -> dict:
    """Keyword coverage of a job description by the resume (0-100), with matched and missing terms."""
    return lt.ats_score(tex, job_description)


@mcp.tool()
async def build_resume(
    tex: Annotated[str | None, Field(description="A complete LaTeX document. Use this OR template_url+body.")] = None,
    template_url: Annotated[str | None, Field(description="Template link whose preamble should be used.")] = None,
    body: Annotated[str | None, Field(description="Content placed between \\begin{document} and \\end{document}.")] = None,
    compile_pdf: Annotated[bool, Field(description="Compile on the server to verify and count pages.")] = True,
) -> dict:
    """Assemble, lint and compile a resume, then return links.

    Returns open_in_overleaf_url (creates a new Overleaf project), pdf_url, tex_url, lint issues, and
    the page count. Raw LaTeX is allowed in `tex` or `body`.
    """
    if tex is None:
        if not (template_url and body):
            return {"error": "Provide `tex`, or both `template_url` and `body`."}
        try:
            template = await fetch_template(template_url)
        except TemplateError as exc:
            return {"error": str(exc)}
        tex = lt.join_document(lt.split_document(template)["preamble"], body)
    if len(tex) > 300_000:
        return {"error": "Document is too large."}

    issues = lt.lint(tex)
    result: dict = {"issues": issues, "tex": tex}
    if compile_pdf:
        res = await compile_tex(tex)
        result["compiled"] = res.ok
        result["pages"] = res.pages
        result["engine"] = res.engine
        if not res.ok:
            result["compile_log"] = res.log
        elif res.pages and res.pages > 1:
            issues.append(
                {"severity": "warning", "line": 0, "rule": "page-count", "message": f"Resume is {res.pages} pages; aim for 1."}
            )
    tex_link = links.tex_url(tex)
    result["tex_url"] = tex_link
    result["pdf_url"] = links.pdf_url(tex)
    result["open_in_overleaf_url"] = open_in_overleaf_url(tex_link)
    if len(tex_link) > 7000:
        result["note"] = "The .tex link is very long; if Overleaf fails to import it, paste the tex into a new project."
    return result


# ---- existing Overleaf projects -------------------------------------------


@mcp.tool()
async def overleaf_list_projects(
    query: Annotated[str | None, Field(description="Optional text to filter project names.")] = None,
) -> dict:
    """List the signed-in user's Overleaf projects (id, name, last updated)."""
    try:
        projects = await ol_list_projects(_cookie())
    except OverleafError as exc:
        return {"error": str(exc)}
    except Exception as exc:  # layout changes / parse failures
        return {"error": f"Could not read the project list: {exc.__class__.__name__}"}
    projects = [p for p in projects if not p["trashed"] and not p["archived"]]
    if query:
        projects = [p for p in projects if query.lower() in (p["name"] or "").lower()]
    projects.sort(key=lambda p: p["last_updated"] or "", reverse=True)
    return {"count": len(projects), "projects": projects[:100]}


@mcp.tool()
async def overleaf_get_project(
    project: Annotated[str, Field(description="Overleaf project URL or 24-character ID.")],
    path: Annotated[str | None, Field(description="File to return the text of. Default: the main .tex file.")] = None,
) -> dict:
    """List an existing Overleaf project's files and return one file's text (default: main .tex)."""
    try:
        pid = parse_project_id(project)
        files = await OverleafClient(_cookie()).download_project(pid)
    except OverleafError as exc:
        return {"error": str(exc)}
    tex_files = sorted(n for n in files if n.endswith(".tex"))
    target = path or next((n for n in tex_files if b"\\documentclass" in files[n]), None)
    out = {"project_id": pid, "files": sorted(files), "tex_files": tex_files, "path": target}
    if target and target in files:
        try:
            out["content"] = files[target].decode("utf-8")
        except UnicodeDecodeError:
            out["content"] = None
            out["note"] = "File is binary."
    elif path:
        out["error"] = f"{path} not found in the project."
    return out


@mcp.tool()
async def overleaf_update_file(
    project: Annotated[str, Field(description="Overleaf project URL or 24-character ID.")],
    path: Annotated[str, Field(description="File path inside the project, e.g. main.tex")],
    content: Annotated[str, Field(description="The complete new file content.")],
    expected_old_sha256: Annotated[
        str | None, Field(description="Optional: SHA-256 of the file as you read it; refuses to overwrite if it changed.")
    ] = None,
) -> dict:
    """Replace a file in an existing Overleaf project (visible in the Overleaf editor).

    Lints the content first and refuses to upload files with LaTeX errors. Overleaf keeps history, so
    the previous version can be restored from the project's History.
    """
    import hashlib

    issues = lt.lint(content) if path.endswith(".tex") and r"\documentclass" in content else []
    errors = [i for i in issues if i["severity"] == "error"]
    if errors:
        return {"updated": False, "reason": "Fix these errors first.", "issues": issues}
    try:
        pid = parse_project_id(project)
        client = OverleafClient(_cookie())
        if expected_old_sha256:
            files = await client.download_project(pid)
            current = files.get(path)
            if current is None or hashlib.sha256(current).hexdigest() != expected_old_sha256:
                return {"updated": False, "reason": "File changed since you read it (or is missing). Re-read it first."}
        await client.upload_file(pid, path, content.encode("utf-8"))
    except OverleafError as exc:
        return {"updated": False, "error": str(exc)}
    return {"updated": True, "project_id": pid, "path": path, "issues": issues,
            "note": "Reload the Overleaf editor tab if it was open."}


def create_app():
    return mcp.streamable_http_app(stateless_http=True, host="0.0.0.0")
