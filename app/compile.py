"""Compile LaTeX to PDF with pdflatex (preferred) or Tectonic."""

from __future__ import annotations

import asyncio
import hashlib
import io
import os
import re
import shutil
import tempfile
from dataclasses import dataclass

from . import config

_lock = asyncio.Semaphore(1)  # small free instances: one compile at a time
_cache: dict[str, "CompileResult"] = {}


@dataclass
class CompileResult:
    ok: bool
    pdf: bytes | None
    pages: int | None
    engine: str
    log: str


def engine_name() -> str | None:
    if shutil.which("pdflatex"):
        return "pdflatex"
    if shutil.which("tectonic"):
        return "tectonic"
    return None


def _sanitize_for_xetex(tex: str) -> str:
    # pdfTeX-only primitives that Tectonic (XeTeX) cannot run; irrelevant for a preview.
    tex = re.sub(r"\\input\{glyphtounicode\}", "", tex)
    tex = re.sub(r"\\pdfgentounicode\s*=\s*\d", "", tex)
    return tex


def _count_pages(pdf: bytes) -> int | None:
    try:
        from pypdf import PdfReader

        return len(PdfReader(io.BytesIO(pdf)).pages)
    except Exception:
        return None


async def compile_tex(tex: str) -> CompileResult:
    key = hashlib.sha256(tex.encode()).hexdigest()
    if key in _cache:
        return _cache[key]
    eng = engine_name()
    if eng is None:
        return CompileResult(False, None, None, "none", "No LaTeX engine (pdflatex/tectonic) installed on this server.")

    async with _lock:
        with tempfile.TemporaryDirectory() as tmp:
            src = tex if eng == "pdflatex" else _sanitize_for_xetex(tex)
            with open(os.path.join(tmp, "main.tex"), "w", encoding="utf-8") as f:
                f.write(src)
            if eng == "pdflatex":
                cmd = ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "-no-shell-escape", "main.tex"]
            else:
                cmd = ["tectonic", "-X", "compile", "--untrusted", "main.tex"]
            try:
                proc = await asyncio.create_subprocess_exec(
                    *cmd, cwd=tmp, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT
                )
                try:
                    out, _ = await asyncio.wait_for(proc.communicate(), timeout=config.COMPILE_TIMEOUT)
                except asyncio.TimeoutError:
                    proc.kill()
                    return CompileResult(False, None, None, eng, "Compile timed out.")
            except FileNotFoundError:
                return CompileResult(False, None, None, eng, f"{eng} not found.")
            log = out.decode("utf-8", "replace")
            pdf_path = os.path.join(tmp, "main.pdf")
            if proc.returncode != 0 or not os.path.exists(pdf_path):
                return CompileResult(False, None, None, eng, log[-2500:])
            with open(pdf_path, "rb") as f:
                pdf = f.read()
    res = CompileResult(True, pdf, _count_pages(pdf), eng, log[-800:])
    _cache[key] = res
    if len(_cache) > 24:
        _cache.pop(next(iter(_cache)))
    return res
