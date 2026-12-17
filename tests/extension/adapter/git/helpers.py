from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import NamedTuple


def git(cwd: Path, *arguments: str) -> str:
    done = subprocess.run(["git", *arguments], cwd=cwd, check=True, capture_output=True, text=True, encoding="utf-8")
    return done.stdout.strip()


class Pair(NamedTuple):
    origin: Path
    clone: Path
