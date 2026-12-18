from __future__ import annotations

import io
import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import yaml
from pydantic import JsonValue

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe

INDEX = ".harness/rules/index.md"


def harness_text(
    tools: Optional[List[str]] = None,
    budget: Optional[Dict[str, JsonValue]] = None,
    rules_module: bool = True,
    scope: str = "project",
) -> str:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["python"],
        "git": {"host": "github"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": tool, "scope": scope} for tool in (tools if tools is not None else ["claude-code"])],
        "modules": {"rules": rules_module},
    }
    if budget is not None:
        data["rules"] = {"budget": budget}
    return yaml.safe_dump(data, sort_keys=False)


def write_bytes(path: Path, size: int, filler: bytes = b"a") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((filler * size)[:size])


def project(
    root: Path,
    tools: Optional[List[str]] = None,
    budget: Optional[Dict[str, JsonValue]] = None,
    rules_module: bool = True,
    scope: str = "project",
) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "harness.yaml").write_text(harness_text(tools, budget, rules_module, scope), encoding="utf-8")


def console() -> Tuple[TerminalConsole, io.StringIO]:
    stream = io.StringIO()
    probe = ModeProbe(
        environment={"NO_COLOR": "1", "COLUMNS": "200"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True
    )
    return TerminalConsole(probe=probe), stream


def words(text: str) -> str:
    return " ".join(text.split())


def lines(stream: io.StringIO) -> List[str]:
    return [words(line) for line in stream.getvalue().splitlines() if line.strip()]


def snapshot(root: Path) -> Dict[str, Tuple[bytes, int]]:
    result: Dict[str, Tuple[bytes, int]] = {}
    for folder, _, names in os.walk(root):
        for name in names:
            path = Path(folder) / name
            result[str(path)] = (path.read_bytes(), path.stat().st_mtime_ns)
    return result


def loaded(root: Path, index_size: int = 100) -> None:
    write_bytes(root / INDEX, index_size)
    write_bytes(root / "CLAUDE.md", 200)
    write_bytes(root / ".claude/rules/index.md", 300)
