import os
from pathlib import Path

os.environ.setdefault("AUTH_DISABLED", "1")

from app import latex_tools as lt, links  # noqa: E402
from app.overleaf import open_in_overleaf_url, parse_project_id  # noqa: E402
from app.templates_fetch import _from_overleaf_html  # noqa: E402

EXAMPLE = (Path(__file__).parent.parent / "Latex resume example.txt").read_text(encoding="utf-8")
# the example has "NN|" line-number prefixes only in the editor view, not on disk
assert r"\documentclass" in EXAMPLE


def rules(issues):
    return {i["rule"] for i in issues}


def test_lint_finds_known_problems_in_example():
    r = rules(lt.lint(EXAMPLE))
    assert "empty-bullet" in r
    assert "empty-link" in r
    assert "missing-space" in r
    assert "bad-escape" in r
    assert "empty-section" not in r  # SUMMARY is only a comment


def test_lint_catches_compile_breakers_from_example():
    r = rules(lt.lint(EXAMPLE))
    assert "list-without-item" in r  # Certifications section
    assert "bad-escape" in r  # \+ typo


def test_lint_ignores_macro_definitions_in_preamble():
    tex = lt.join_document(
        "\\documentclass{article}\n\\newcommand{\\resumeSubItem}[1]{\\resumeItem{#1}}", "\\section{A}\nx\n"
    )
    assert "unescaped-special" not in rules(lt.lint(tex))


def test_lint_clean_document_has_no_errors():
    tex = lt.join_document("\\documentclass{article}", "\\section{A}\nHello\n")
    assert not [i for i in lt.lint(tex) if i["severity"] == "error"]


def test_lint_detects_unbalanced():
    assert "env-unclosed" in rules(lt.lint("\\documentclass{a}\\begin{document}\\begin{itemize}\\end{document}"))
    assert "brace-open" in rules(lt.lint("\\documentclass{a}\\begin{document}{x\\end{document}"))


def test_split_and_commands():
    parts = lt.split_document(EXAMPLE)
    names = {c["name"]: c["args"] for c in lt.list_commands(parts["preamble"])}
    assert names["\\resumeSubheading"] == 4
    assert names["\\resumeItem"] == 1
    assert names["\\resumeProjectHeading"] == 2
    use = lt.sample_usages(parts["body"], lt.list_commands(parts["preamble"]))
    assert "\\resumeSubheading" in use


def test_join_roundtrip_compiles_structure():
    p = lt.split_document(EXAMPLE)
    tex = lt.join_document(p["preamble"], p["body"])
    assert tex.count("\\begin{document}") == 1 and tex.rstrip().endswith("\\end{document}")


def test_outline():
    o = lt.outline(EXAMPLE)
    titles = [s["title"] for s in o["sections"]]
    assert titles[:2] == ["Experience", "Projects"]
    exp = o["sections"][0]
    assert exp["entries"][0]["fields"][0] == "Associate AI Engineer"
    assert any("heart disease" in b.lower() for b in o["sections"][0]["bullets"])


def test_escape():
    assert lt.escape_latex("R&D 100% #1 a_b") == r"R\&D 100\% \#1 a\_b"


def test_ats():
    jd = "Looking for a Python and TensorFlow engineer with machine learning and Kubernetes experience."
    r = lt.ats_score(EXAMPLE, jd)
    assert "python" in r["matched"] and "kubernetes" in r["missing"]
    assert 0 < r["score"] < 100


def test_token_roundtrip_and_tamper():
    t = links.make_token("tex", "hello \\LaTeX é")
    assert links.read_token("tex", t) == "hello \\LaTeX é"
    assert links.read_token("pdf", t) is None  # kind-bound
    assert links.read_token("tex", t[:-3] + "AAA") is None


def test_overleaf_helpers():
    assert parse_project_id("https://www.overleaf.com/project/5f1e2d3c4b5a69788776655a") == "5f1e2d3c4b5a69788776655a"
    u = open_in_overleaf_url("https://x.example/f/abc/main.tex")
    assert u.startswith("https://www.overleaf.com/docs?snip_uri=https%3A%2F%2Fx.example")


def test_template_html_extraction():
    page = "<html><pre><code>\\documentclass{article}\n\\begin{document}A &amp; B\\end{document}</code></pre></html>"
    assert "A & B" in _from_overleaf_html(page)
