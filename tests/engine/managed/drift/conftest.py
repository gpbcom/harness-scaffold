from __future__ import annotations

import hashlib
import io
from pathlib import Path
from typing import Callable, Dict, NamedTuple, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe


class DriftScope(NamedTuple):
    root: Path
    expected: Dict[str, str]


@pytest.fixture
def scope(tmp_path: Path) -> DriftScope:
    files = {
        ".claude/agents/planner.md": b"# Planner\nPlans the work.\n",
        ".claude/agents/worker.md": b"# Worker\nDoes the work.\n",
        "CLAUDE.md": b"# Project\nRules.\n",
    }
    expected: Dict[str, str] = {}
    for relative, data in files.items():
        target = tmp_path.joinpath(*relative.split("/"))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        expected[relative] = "sha256:" + hashlib.sha256(data).hexdigest()
    override = tmp_path / ".hscaffold" / "overrides" / "CLAUDE.md"
    override.parent.mkdir(parents=True, exist_ok=True)
    override.write_bytes(b"# Mine\n")
    return DriftScope(root=tmp_path, expected=expected)


@pytest.fixture
def snapshot() -> Callable[[Path], Dict[str, Tuple[bytes, int]]]:
    def take(root: Path) -> Dict[str, Tuple[bytes, int]]:
        result: Dict[str, Tuple[bytes, int]] = {}
        for path in sorted(root.rglob("*")):
            data = path.read_bytes() if path.is_file() else b""
            result[path.relative_to(root).as_posix()] = (data, path.stat().st_mtime_ns)
        return result

    return take


@pytest.fixture
def plain_console() -> Tuple[TerminalConsole, io.StringIO]:
    """Build a plain console on a string stream, and return it with the stream."""
    stream = io.StringIO()
    probe = ModeProbe(
        environment={"TERM": "xterm-256color", "COLUMNS": "120", "NO_COLOR": "1"},
        stdout=stream,
        stdin=io.StringIO(),
        plain=True,
    )
    return TerminalConsole(probe=probe), stream
