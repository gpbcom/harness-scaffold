from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.models.ai_adapters.enums import FileKind
from hscaffold.models.ai_adapters.file_specs.file_spec import FileSpec
from hscaffold.models.config.ai_tools.enums import AiToolScope
from hscaffold.models.lifecycle.roots.roots import ScopeRoots
from hscaffold.modules.lifecycle.upgrades.upgrade import Upgrade
from hscaffold.terminal.consoles.console import TerminalConsole
from tests.lifecycle.echo_adapter import EchoAdapter
from tests.lifecycle.fixed_toolset import FixedToolset
from tests.lifecycle.tty_probe import TtyProbe

INSTRUCTIONS_PATH = "CLAUDE.md"
AGENT_PATH = ".claude/agents/planner.md"
INSTRUCTIONS_TEMPLATE = "# Rules of {{project.name}}\n"
AGENT_TEMPLATE = "Planner of {{project.name}}.\n"
NEWER_AGENT_TEMPLATE = "Planner of {{project.name}}, newer.\n"
INSTRUCTIONS_TEXT = b"# Rules of demo\n"
AGENT_TEXT = b"Planner of demo.\n"
NEWER_AGENT_TEXT = b"Planner of demo, newer.\n"
HAND_EDITED = b"# Rules of demo, edited by hand\n"
OVERRIDE_TEXT = b"Our own rules.\n"
ENGINE_VERSION = "1.0.0"
CONFIG_TEXT = (
    "project:\n"
    "  name: demo\n"
    "languages:\n"
    "- python\n"
    "git:\n"
    "  host: github\n"
    "project-management:\n"
    "  tool: none\n"
    "ai-tools:\n"
    "- id: claude-code\n"
    "  scope: project\n"
)


def instructions_spec() -> FileSpec:
    return FileSpec(
        kind=FileKind.INSTRUCTIONS,
        path=INSTRUCTIONS_PATH,
        template="instructions.md",
        template_version="1.0.0",
        repository_only=False,
    )


def agent_spec() -> FileSpec:
    return FileSpec(
        kind=FileKind.AGENT,
        path=AGENT_PATH,
        template="agent.md",
        template_version="1.0.0",
        repository_only=False,
    )


def write_templates(folder: Path, instructions: str = INSTRUCTIONS_TEMPLATE, agent: str = AGENT_TEMPLATE) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "instructions.md").write_text(instructions, encoding="utf-8")
    (folder / "agent.md").write_text(agent, encoding="utf-8")


def build_upgrade(
    roots: ScopeRoots,
    templates: Path,
    specs: Sequence[FileSpec],
    answers: str = "",
    interactive: bool = True,
    scope: Optional[AiToolScope] = None,
    dry_run: bool = False,
    assume_yes: bool = False,
) -> Tuple[Upgrade, TtyProbe]:
    probe = TtyProbe(answers=answers, interactive=interactive)
    toolset = FixedToolset({"claude-code": EchoAdapter(specs)}, templates)
    upgrade = Upgrade(
        roots,
        ENGINE_VERSION,
        scope=scope,
        dry_run=dry_run,
        assume_yes=assume_yes,
        toolset=toolset,
        console=TerminalConsole(probe=probe),
    )
    return upgrade, probe


def install(roots: ScopeRoots, templates: Path, specs: Sequence[FileSpec]) -> None:
    upgrade, _ = build_upgrade(roots, templates, specs, assume_yes=True)
    upgrade.upgrade()


def snapshot(root: Path) -> Dict[str, Tuple[Optional[bytes], int]]:
    """Every file of a folder with its bytes and modification time, and every folder with None."""
    result: Dict[str, Tuple[Optional[bytes], int]] = {}
    for path in sorted(root.rglob("*")):
        key = path.relative_to(root).as_posix()
        result[key] = (path.read_bytes(), path.stat().st_mtime_ns) if path.is_file() else (None, 0)
    return result


def backup_files(root: Path) -> List[Path]:
    folder = root / ".hscaffold" / "backups"
    return sorted(path for path in folder.rglob("*") if path.is_file()) if folder.is_dir() else []
