from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Tuple

TARGET = ".claude/agents/planner.md"
EXTEND_HEADER = "<!-- hscaffold-override: extend -->"
OVERRIDES_FOLDER = ".hscaffold/overrides"


def write_override(root: Path, target: str, data: bytes, folder: str = OVERRIDES_FOLDER) -> Path:
    path = root / folder / target
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def snapshot(root: Path, folder: str = OVERRIDES_FOLDER) -> Dict[str, Tuple[bytes, int]]:
    base = root / folder
    result: Dict[str, Tuple[bytes, int]] = {}
    if not base.exists():
        return result
    for path in sorted(base.rglob("*")):
        if path.is_file():
            result[path.relative_to(base).as_posix()] = (path.read_bytes(), path.stat().st_mtime_ns)
    return result
