"""Build the ChatGPT bundle: one knowledge file per skill (references appended).

  python scripts/build_chatgpt_bundle.py

Output: chatgpt/knowledge/<skill>.md   (upload these to a Custom GPT or Project)
        chatgpt/instructions.md        (paste into the GPT's Instructions; kept under 8000 chars)
"""

import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")
OUT = os.path.join(ROOT, "chatgpt", "knowledge")


def main() -> int:
    os.makedirs(OUT, exist_ok=True)
    for name in sorted(os.listdir(SKILLS)):
        sdir = os.path.join(SKILLS, name)
        if not os.path.isdir(sdir):
            continue
        text = open(os.path.join(sdir, "SKILL.md"), encoding="utf-8").read()
        text = re.sub(r"\A---.*?---\s*", "", text, count=1, flags=re.S)
        parts = [f"# SKILL: {name}\n\n{text.strip()}\n"]
        refs = os.path.join(sdir, "references")
        if os.path.isdir(refs):
            for r in sorted(os.listdir(refs)):
                body = open(os.path.join(refs, r), encoding="utf-8").read().strip()
                parts.append(f"\n\n---\n# REFERENCE: {name}/{r}\n\n{body}\n")
        with open(os.path.join(OUT, f"{name}.md"), "w", encoding="utf-8") as f:
            f.write("".join(parts))
        print(f"wrote chatgpt/knowledge/{name}.md")
    ins = os.path.join(ROOT, "chatgpt", "instructions.md")
    n = len(open(ins, encoding="utf-8").read()) if os.path.exists(ins) else 0
    print(f"instructions.md: {n} chars (limit 8000)")
    return 0 if n <= 8000 else 1


if __name__ == "__main__":
    sys.exit(main())
