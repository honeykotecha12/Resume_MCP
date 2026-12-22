"""Pure LaTeX helpers: escape, split, parse, lint, ATS scoring. No I/O."""

from __future__ import annotations

import re
from collections import Counter

# --------------------------------------------------------------------------
# Escaping
# --------------------------------------------------------------------------

_ESC = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def escape_latex(text: str) -> str:
    """Escape plain text so it is safe inside a LaTeX argument."""
    return "".join(_ESC.get(c, c) for c in text)


# --------------------------------------------------------------------------
# Brace-aware scanning
# --------------------------------------------------------------------------


def strip_comments(tex: str) -> str:
    """Remove % comments (respecting \\%)."""
    return re.sub(r"(?<!\\)%.*", "", tex)


def read_braced(s: str, i: int) -> tuple[str, int] | None:
    """If s[i] (after whitespace) starts a {group}, return (inner, index_after)."""
    n = len(s)
    while i < n and s[i] in " \t\r\n":
        i += 1
    if i >= n or s[i] != "{":
        return None
    depth = 0
    start = i + 1
    j = i
    while j < n:
        c = s[j]
        if c == "\\":
            j += 2
            continue
        if c == "%":  # comment to end of line
            while j < n and s[j] != "\n":
                j += 1
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return s[start:j], j + 1
        j += 1
    return None


def read_args(s: str, i: int, count: int) -> tuple[list[str], int] | None:
    args: list[str] = []
    for _ in range(count):
        got = read_braced(s, i)
        if got is None:
            return None
        arg, i = got
        args.append(arg)
    return args, i


# --------------------------------------------------------------------------
# Template structure
# --------------------------------------------------------------------------


def split_document(tex: str) -> dict[str, str]:
    """Split into preamble / body. body excludes begin/end document."""
    m = re.search(r"\\begin\{document\}", tex)
    if not m:
        return {"preamble": tex, "body": ""}
    preamble = tex[: m.start()]
    rest = tex[m.end():]
    e = rest.rfind(r"\end{document}")
    body = rest[:e] if e != -1 else rest
    return {"preamble": preamble.rstrip() + "\n", "body": body.strip("\n") + "\n"}


def join_document(preamble: str, body: str) -> str:
    return preamble.rstrip() + "\n\n\\begin{document}\n\n" + body.strip("\n") + "\n\n\\end{document}\n"


_CMD_DEF = re.compile(r"\\(?:re)?newcommand\s*\{?\\(?P<name>[A-Za-z@]+)\}?\s*(?:\[(?P<n>\d)\])?")


def list_commands(preamble: str) -> list[dict]:
    """Custom commands defined in a preamble, with argument counts."""
    pre = strip_comments(preamble)
    out = []
    for m in _CMD_DEF.finditer(pre):
        name = m.group("name")
        if name.startswith(("label", "headrule", "footrule")) or name in ("labelitemi", "labelitemii"):
            continue
        n = int(m.group("n") or 0)
        got = read_braced(pre, m.end())
        definition = (got[0].strip()[:160] if got else "")
        out.append({"name": "\\" + name, "args": n, "definition": re.sub(r"\s+", " ", definition)})
    return out


def sample_usages(body: str, commands: list[dict], limit: int = 1) -> dict[str, list[str]]:
    """First example usages of each custom command, taken from the template body."""
    usages: dict[str, list[str]] = {}
    for c in commands:
        name = c["name"]
        for m in re.finditer(re.escape(name) + r"(?![A-Za-z])", body):
            got = read_args(body, m.end(), c["args"]) if c["args"] else ([], m.end())
            if got is None:
                continue
            usages.setdefault(name, []).append(re.sub(r"\s+", " ", body[m.start(): got[1]]).strip()[:300])
            if len(usages[name]) >= limit:
                break
    return usages


def outline(tex: str) -> dict:
    """Structured outline of an existing resume (sections, entries, bullets)."""
    body = strip_comments(split_document(tex)["body"] or tex)
    sections = []
    matches = list(re.finditer(r"\\section\*?\s*\{([^{}]*)\}", body))
    for idx, m in enumerate(matches):
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(body)
        chunk = body[m.end():end]
        entries = []
        for em in re.finditer(r"\\(resumeSubheading|resumeProjectHeading|resumeSubSubheading)(?![A-Za-z])", chunk):
            n = {"resumeSubheading": 4, "resumeProjectHeading": 2, "resumeSubSubheading": 2}[em.group(1)]
            got = read_args(chunk, em.end(), n)
            if got:
                entries.append({"type": em.group(1), "fields": [a.strip() for a in got[0]]})
        bullets = []
        for bm in re.finditer(r"\\resumeItem\s*", chunk):
            got = read_braced(chunk, bm.end())
            if got:
                bullets.append(got[0].strip())
        sections.append({"title": m.group(1).strip(), "entries": entries, "bullets": bullets})
    header = re.search(r"\\begin\{center\}(.*?)\\end\{center\}", body, re.S)
    return {
        "header_raw": header.group(1).strip() if header else None,
        "sections": sections,
    }


# --------------------------------------------------------------------------
# Plain text + lint
# --------------------------------------------------------------------------


def plain_text(tex: str) -> str:
    """Rough plain-text view of a resume body (what an ATS would read)."""
    t = strip_comments(split_document(tex)["body"] or tex)
    t = re.sub(r"\\href\s*\{[^{}]*\}\s*\{", "{", t)
    t = re.sub(r"\\(?:textbf|textit|emph|underline|small|large|Large|Huge|scshape|bfseries|textsc)\b", "", t)
    t = re.sub(r"\\(?:begin|end)\{[^{}]*\}(\[[^\]]*\])?", " ", t)
    t = re.sub(r"\\(?:vspace|hspace)\*?\{[^{}]*\}", " ", t)
    t = re.sub(r"\\[A-Za-z]+\*?", " ", t)
    t = t.replace("\\\\", "\n").replace("\\&", "&").replace("\\%", "%").replace("\\$", "$").replace("\\_", "_")
    t = re.sub(r"[{}$~|]", " ", t)
    t = re.sub(r"[ \t]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n", t).strip()


WEAK_STARTS = (
    "responsible for", "worked on", "helped", "assisted", "gained experience", "involved in",
    "participated in", "duties included", "tasked with", "strengthened foundational", "advanced knowledge",
)


def _line_of(tex: str, pos: int) -> int:
    return tex.count("\n", 0, pos) + 1


def lint(tex: str) -> list[dict]:
    """Return a list of {severity, line, rule, message}. severity: error|warning|info."""
    issues: list[dict] = []

    def add(sev: str, pos: int, rule: str, msg: str):
        issues.append({"severity": sev, "line": _line_of(tex, pos), "rule": rule, "message": msg})

    # Work on a version with comments blanked (same length, so line numbers stay valid).
    code = re.sub(r"(?<!\\)%.*", lambda m: " " * len(m.group(0)), tex)

    if r"\documentclass" not in code:
        add("error", 0, "no-documentclass", r"Missing \documentclass.")
    if r"\begin{document}" not in code or r"\end{document}" not in code:
        add("error", 0, "no-document", r"Missing \begin{document} or \end{document}.")

    # Environment balance
    stack: list[tuple[str, int]] = []
    for m in re.finditer(r"\\(begin|end)\{([^{}]+)\}", code):
        kind, env = m.group(1), m.group(2)
        if kind == "begin":
            stack.append((env, m.start()))
        elif stack and stack[-1][0] == env:
            stack.pop()
        else:
            add("error", m.start(), "env-mismatch", f"\\end{{{env}}} does not match the open environment.")
    for env, pos in stack:
        add("error", pos, "env-unclosed", f"\\begin{{{env}}} is never closed.")

    # Brace balance (ignoring escaped braces)
    depth = 0
    for m in re.finditer(r"(?<!\\)[{}]", code):
        depth += 1 if m.group(0) == "{" else -1
        if depth < 0:
            add("error", m.start(), "brace-extra", "Unmatched closing brace }.")
            depth = 0
    if depth > 0:
        add("error", len(code) - 1, "brace-open", f"{depth} unclosed opening brace(s) {{.")

    # Empty content
    for m in re.finditer(r"\\resumeItem\s*\{\s*\}", code):
        add("error", m.start(), "empty-bullet", "Empty \\resumeItem{} renders as a blank bullet.")
    for m in re.finditer(r"\\item\s*(?=\\item|\\end\{)", code):
        add("warning", m.start(), "empty-item", "Empty \\item.")
    for m in re.finditer(r"\\href\s*\{\s*\}", code):
        add("warning", m.start(), "empty-link", "\\href{} has no URL; the link goes nowhere.")
    for m in re.finditer(r"\\section\*?\s*\{([^{}]*)\}\s*(?=\\section|\\end\{document\}|$)", code):
        add("warning", m.start(), "empty-section", f"Section '{m.group(1)}' has no content.")

    # A list opened directly inside another list, with no \item in between, fails to compile.
    for m in re.finditer(
        r"(\\resumeSubHeadingListStart|\\begin\{itemize\}(?:\[[^\]]*\])?)\s*(\\resumeItemListStart|\\begin\{itemize\})", code
    ):
        add("error", m.start(), "list-without-item",
            "A list starts directly inside another list without \\item (LaTeX: 'missing \\item'). "
            "Remove the outer list or put an \\item before the inner one.")

    # Typography mistakes
    for m in re.finditer(r"\\(?:textbf|emph|textit)\{[^{}]*\}[A-Za-z]", code):
        add("warning", m.start(), "missing-space", "Missing space after a closing brace before a word.")
    for m in re.finditer(r"\\\+|\\\.(?!\s)", code):
        add("error", m.start(), "bad-escape", "Invalid escape sequence (\\+ is not a LaTeX command; use + or \\textbf{+}).")
    for m in re.finditer(r"(?<![\\\w])([A-Za-z]{2,})\s+\1(?![A-Za-z])", code):
        if m.group(1).lower() not in {"that", "had"}:
            add("info", m.start(), "repeated-word", f"Repeated word '{m.group(1)}'.")

    # Unescaped specials in bullet text
    doc_start = code.find("\\begin{document}")
    for bm in re.finditer(r"\\resumeItem\s*", code):
        if bm.start() < doc_start:  # skip macro definitions in the preamble
            continue
        got = read_braced(code, bm.end())
        if not got:
            continue
        text = got[0]
        plain = re.sub(r"\\[A-Za-z]+|\\.", "", text)
        if re.search(r"(?<!\\)[&#]", text) or re.search(r"(?<![\\$])_", plain):
            add("error", bm.start(), "unescaped-special", "Unescaped & # or _ in bullet text; escape it (\\& \\# \\_).")
        # bullet quality
        words = plain_text(text).strip()
        low = words.lower()
        if low.startswith(WEAK_STARTS):
            add("info", bm.start(), "weak-verb", "Starts with a weak phrase; lead with a strong action verb.")
        if words and not re.search(r"\d", words) and len(words) > 40:
            add("info", bm.start(), "no-metric", "No number or measurable result in this bullet.")
        if len(words) > 230:
            add("warning", bm.start(), "long-bullet", "Bullet is long (likely 3+ lines); aim for 1-2 lines.")
        if re.search(r"\b(achieving|improving|reaching) (accuracy|performance|efficiency)\b", low):
            add("warning", bm.start(), "missing-value", "Result named without its value (e.g. 'accuracy' with no %).")

    return sorted(issues, key=lambda i: ({"error": 0, "warning": 1, "info": 2}[i["severity"]], i["line"]))


# --------------------------------------------------------------------------
# ATS keyword matching
# --------------------------------------------------------------------------

_STOP = set(
    """a about above after again all also am an and any are as at be because been before being below between both but by
can could did do does doing down during each few for from further had has have having he her here hers him his how i if
in into is it its itself just me more most my no nor not now of off on once only or other our out over own same she should
so some such than that the their them then there these they this those through to too under until up us very was we were
what when where which while who whom why will with would you your youll yourself work working experience years year
ability strong skills skill team teams role join looking including etc must plus preferred required requirements responsibilities
candidate position company job apply new use using used well may per across within""".split()
)

# Multi-word / symbol-bearing terms the plain tokenizer would split or miss.
_PHRASES = [
    "machine learning", "deep learning", "natural language processing", "computer vision", "data science",
    "data analysis", "data engineering", "data structures", "rest api", "ci/cd", "unit testing", "version control",
    "problem solving", "large language models", "power bi", "scikit-learn", "node.js", "react.js", "c++", "c#",
    "project management", "stakeholder management", "a/b testing", "feature engineering", "model deployment",
]


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower())


def _terms(text: str) -> list[str]:
    t = _norm(text)
    found = [p for p in _PHRASES if p in t]
    words = re.findall(r"[a-z][a-z0-9+#.\-]{1,}", t)
    words = [w.strip(".-") for w in words]
    words = [w for w in words if w and w not in _STOP and len(w) > 1]
    return found + words


def ats_score(resume_tex: str, job_description: str, top_n: int = 40) -> dict:
    """Keyword coverage of the job description by the resume."""
    resume_text = _norm(plain_text(resume_tex))
    resume_words = set(re.findall(r"[a-z][a-z0-9+#.\-]{1,}", resume_text)) | {p for p in _PHRASES if p in resume_text}
    resume_words = {w.strip(".-") for w in resume_words}

    counts = Counter(_terms(job_description))
    ranked = [t for t, _ in counts.most_common(top_n)]
    if not ranked:
        return {"score": 0, "matched": [], "missing": [], "note": "No keywords found in the job description."}

    def present(term: str) -> bool:
        return term in resume_words or (" " in term and term in resume_text)

    matched = [t for t in ranked if present(t)]
    missing = [t for t in ranked if not present(t)]
    weight = sum(counts[t] for t in ranked)
    got = sum(counts[t] for t in matched)
    return {
        "score": round(100 * got / weight) if weight else 0,
        "matched": matched,
        "missing": missing,
        "note": "Add missing keywords only where they are true for you, in bullets or the skills section.",
    }
