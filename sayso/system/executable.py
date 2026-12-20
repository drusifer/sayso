"""Resolve executable files at the process edge without evaluating shell wrappers."""

import os
import shutil
from pathlib import Path


def resolve(name: str, *, which=shutil.which) -> str | None:
    candidate = which(name)
    if candidate is None or os.name != "nt":
        return candidate
    path = Path(candidate)
    if path.suffix.lower() not in (".cmd", ".bat", ".ps1"):
        return candidate
    # npm's Codex wrapper delegates to its packaged native binary. Locate that
    # binary directly; never interpolate a transcript into cmd or PowerShell.
    if path.stem.lower() == "codex":
        package = path.parent / "node_modules" / "@openai" / "codex"
        for pattern in (
            "vendor/*-pc-windows-msvc/codex/codex.exe",
            "node_modules/@openai/codex-win32-*/vendor/*-pc-windows-msvc/bin/codex.exe",
        ):
            matches = list(package.glob(pattern))
            if len(matches) == 1 and matches[0].is_file():
                return str(matches[0])
    return None
