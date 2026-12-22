"""Structural check for the plugin: manifest, skill frontmatter, referenced files, cross-skill names.

Run from the plugin folder:  python scripts/validate_plugin.py
"""

import json
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL_PREFIXES = ("build_", "lint_", "ats_", "import_", "overleaf_")


def main() -> int:
    claude = json.load(open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8"))
    codex = json.load(open(os.path.join(ROOT, ".codex-plugin", "plugin.json"), encoding="utf-8"))
    pre = []
    if claude["name"] != codex["name"] or claude["version"] != codex["version"]:
        pre.append("claude and codex manifests differ in name/version")
    if codex.get("skills") != "./skills/":
        pre.append("codex manifest 'skills' must be './skills/'")
    skills_dir = os.path.join(ROOT, "skills")
    skills = sorted(d for d in os.listdir(skills_dir) if os.path.isdir(os.path.join(skills_dir, d)))
    problems = list(pre)
    for s in skills:
        text = open(os.path.join(skills_dir, s, "SKILL.md"), encoding="utf-8").read()
        fm = yaml.safe_load(text.split("---")[1])
        if fm.get("name") != s:
            problems.append(f"{s}: frontmatter name is {fm.get('name')!r}")
        if not fm.get("description") or len(fm["description"]) > 1024:
            problems.append(f"{s}: description missing or over 1024 chars")
        if "CLAUDE_PLUGIN_ROOT" in text:
            problems.append(f"{s}: uses CLAUDE_PLUGIN_ROOT (not portable); use skill-relative paths")
        for ref in re.findall(r"`(references/\S+?\.md)`", text):
            if not os.path.exists(os.path.join(skills_dir, s, ref)):
                problems.append(f"{s}: missing referenced file {ref}")
        for name in set(re.findall(r"`([a-z]+(?:-[a-z]+)+)`", text)):
            if name not in skills:
                problems.append(f"{s}: mentions unknown skill `{name}`")
        print(f"{s:28} description={len(fm['description']):4} chars  SKILL.md={len(text):6} chars")
    for p in problems:
        print("PROBLEM:", p)
    print("OK" if not problems else f"{len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
