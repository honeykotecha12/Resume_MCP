"""Compile the example resume (with its known \\+ typo and empty bullet repaired) to example.pdf."""

import asyncio
import os
import re

os.environ.setdefault("AUTH_DISABLED", "1")

from app import latex_tools as lt  # noqa: E402
from app.compile import compile_tex  # noqa: E402

tex = open("Latex resume example.txt", encoding="utf-8").read()
tex = tex.replace("\\+\\ ", "+ ").replace("\\resumeItem{}\n", "")
print("lint before repair:", sorted({i["rule"] for i in lt.lint(tex) if i["severity"] == "error"}))
tex = re.sub(
    r"\\resumeSubHeadingListStart(\s*\\resumeItemListStart.*?\\resumeItemListEnd)\s*\\resumeSubHeadingListEnd",
    r"\1", tex, flags=re.S,
)
print("lint errors:", [i["rule"] for i in lt.lint(tex) if i["severity"] == "error"])
r = asyncio.run(compile_tex(tex))
print("ok:", r.ok, "pages:", r.pages, "engine:", r.engine)
if r.ok:
    open("example.pdf", "wb").write(r.pdf)
else:
    print(r.log[-600:])
