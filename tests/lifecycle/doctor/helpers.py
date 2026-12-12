from __future__ import annotations

from pathlib import Path
from typing import Dict, Mapping, Optional, Sequence, Tuple

from hscaffold.managed.generation.generation import Generation
from hscaffold.model.ai.availability.availability import ToolAvailability
from hscaffold.model.ai.lack.lack import Lack
from hscaffold.model.config.ai.tool.enums import AiToolScope
from hscaffold.model.lifecycle.root.roots import ScopeRoots
from hscaffold.model.managed.enums import ManagedFileKind
from hscaffold.model.managed.file.file import ManagedFile
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.terminal.console.console import TerminalConsole
from tests.lifecycle.echo import EchoAdapter
from tests.lifecycle.fixed_toolset import FixedToolset
from tests.lifecycle.tty import TtyProbe

VERSION = "1.2.3"
HARNESS_YAML = (
    "project:\n"
    "  name: acme-api\n"
    "  description: Billing API for Acme\n"
    "languages:\n"
    "- python\n"
    "git:\n"
    "  host: github\n"
    "  main-branch: main\n"
    "  development-branch: develop\n"
    "project-management:\n"
    "  tool: jira\n"
    "  site: https://acme.atlassian.net\n"
    "  project: PRJ\n"
    "ai-tools:\n"
    "- id: claude-code\n"
    "  scope: project\n"
    "modules:\n"
    "  tickets: true\n"
    "  specs: true\n"
    "  board: true\n"
    "  rules: true\n"
    "  qa: false\n"
)
FILES: Dict[str, bytes] = {"CLAUDE.md": b"# Project\n", ".claude/agents/planner.md": b"# Planner\n"}
DRIFT_FIX = "Move the change to .hscaffold/overrides/, then run hscaffold upgrade."


def install(root: Path, scope: AiToolScope, files: Optional[Mapping[str, bytes]] = None) -> None:
    """Install files in a scope root with a real generation, so that its manifest is real."""
    root.mkdir(parents=True, exist_ok=True)
    batch = [
        (
            ManagedFile.model_validate(
                {"path": path, "tool": "claude-code", "kind": ManagedFileKind("rule"), "template": f"rule/{path}.j2"}
            ),
            content,
        )
        for path, content in (files if files is not None else FILES).items()
    ]
    Generation(root, scope, VERSION).generate(batch)


def snapshot(root: Path) -> Dict[str, Tuple[bytes, int]]:
    """Take every byte and every modification time of a folder."""
    result: Dict[str, Tuple[bytes, int]] = {}
    for path in sorted(root.rglob("*")):
        data = path.read_bytes() if path.is_file() else b""
        result[path.relative_to(root).as_posix()] = (data, path.stat().st_mtime_ns)
    return result


def a_doctor(
    roots: ScopeRoots,
    scope: Optional[AiToolScope] = None,
    drift_only: bool = False,
    availability: Optional[ToolAvailability] = None,
    lacks: Sequence[Lack] = (),
) -> Tuple[Doctor, TtyProbe]:
    """Build a doctor on real folders, a stand-in adapter and a non-interactive console."""
    probe = TtyProbe(interactive=False)
    toolset = FixedToolset({"claude-code": EchoAdapter((), availability, lacks)}, roots.project / "templates")
    doctor = Doctor(
        roots,
        VERSION,
        scope=scope,
        drift_only=drift_only,
        toolset=toolset,
        console=TerminalConsole(probe=probe),
    )
    return doctor, probe
