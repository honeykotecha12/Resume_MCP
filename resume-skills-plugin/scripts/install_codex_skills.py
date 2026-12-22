"""Install these skills for Codex without the plugin system.

  python scripts/install_codex_skills.py            # user-wide: ~/.agents/skills
  python scripts/install_codex_skills.py --repo .   # one repo: ./.agents/skills (+ AGENTS.md hint)
  python scripts/install_codex_skills.py --legacy   # also copy to ~/.codex/skills (older Codex versions)
  python scripts/install_codex_skills.py --link     # symlink instead of copy (edits stay live)

Restart Codex afterwards, then use /skills or type $resume-strategist.
"""

import argparse
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "skills")
MARK = "<!-- resume-skills -->"


def install(dest: str, link: bool) -> None:
    os.makedirs(dest, exist_ok=True)
    for name in sorted(os.listdir(SRC)):
        s = os.path.join(SRC, name)
        if not os.path.isdir(s):
            continue
        d = os.path.join(dest, name)
        if os.path.lexists(d):
            if os.path.islink(d) or os.path.isfile(d):
                os.unlink(d)
            else:
                shutil.rmtree(d)
        if link:
            os.symlink(s, d, target_is_directory=True)
        else:
            shutil.copytree(s, d)
        print(f"  {'linked' if link else 'copied'} {name} -> {d}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", help="install into <repo>/.agents/skills instead of user-wide")
    ap.add_argument("--legacy", action="store_true", help="also install to ~/.codex/skills")
    ap.add_argument("--link", action="store_true", help="symlink instead of copy")
    a = ap.parse_args()

    targets = []
    if a.repo:
        repo = os.path.abspath(a.repo)
        targets.append(os.path.join(repo, ".agents", "skills"))
    else:
        targets.append(os.path.join(os.path.expanduser("~"), ".agents", "skills"))
    if a.legacy:
        targets.append(os.path.join(os.path.expanduser("~"), ".codex", "skills"))

    for t in targets:
        print(f"Installing to {t}")
        try:
            install(t, a.link)
        except OSError as e:
            print(f"  failed: {e}\n  (symlinks on Windows need Developer Mode/admin; rerun without --link)")
            return 1

    if a.repo:
        agents = os.path.join(repo, "AGENTS.md")
        existing = open(agents, encoding="utf-8").read() if os.path.exists(agents) else ""
        if MARK not in existing:
            hint = open(os.path.join(ROOT, "AGENTS.md"), encoding="utf-8").read()
            with open(agents, "a", encoding="utf-8") as f:
                f.write(f"\n{MARK}\n{hint}")
            print(f"Appended resume guidance to {agents}")
    print("Done. Restart Codex, then try: $resume-strategist review my resume")
    return 0


if __name__ == "__main__":
    sys.exit(main())
