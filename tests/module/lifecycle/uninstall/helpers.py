from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.generation.generation import Generation
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from tests.module.lifecycle.tty import TtyProbe

ENGINE_VERSION = "1.0.0"
MANAGED_PATHS = [".claude/agents/planner.md", ".claude/rules/one.md", "CLAUDE.md"]
UNMANAGED_PATH = ".claude/rules/mine.md"
HARNESS_YAML = "ai-tools:\n  - claude-code\n"


def a_file(path: str, content: bytes) -> Tuple[ManagedFile, bytes]:
    return (
        ManagedFile.model_validate(
            {"path": path, "tool": "claude-code", "kind": ManagedFileKind.RULE, "template": f"rule/{path}.j2"}
        ),
        content,
    )


def content_of(path: str) -> bytes:
    return f"# {path}\nManaged content.\n".encode()


def install(root: Path, scope: AiToolScope, paths: Optional[List[str]] = None) -> None:
    root.mkdir(parents=True, exist_ok=True)
    chosen = MANAGED_PATHS if paths is None else paths
    Generation(root, scope, ENGINE_VERSION).generate([a_file(path, content_of(path)) for path in chosen])


def snapshot(root: Path) -> Dict[str, Tuple[str, str]]:
    """Every path below root with its kind and the hash of its bytes."""
    taken: Dict[str, Tuple[str, str]] = {}
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root).as_posix()
        if path.is_symlink():
            taken[relative] = ("link", str(path.readlink()))
        elif path.is_dir():
            taken[relative] = ("dir", "")
        else:
            taken[relative] = ("file", hashlib.sha256(path.read_bytes()).hexdigest())
    return taken


def output_of(console: TerminalConsole) -> str:
    """Everything the console wrote to its in-memory stream."""
    probe = console.probe
    assert isinstance(probe, TtyProbe)
    return probe.output.getvalue()
