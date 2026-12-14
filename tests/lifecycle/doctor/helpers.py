from __future__ import annotations

import sys
from pathlib import Path
from types import ModuleType
from typing import Dict, Mapping, Optional, Sequence, Tuple

from hscaffold.adapter.git.host import GitHostAdapter
from hscaffold.adapter.git.host_resolver import HostResolver
from hscaffold.managed.generation.generation import Generation
from hscaffold.model.ai.availability.availability import ToolAvailability
from hscaffold.model.ai.lack.lack import Lack
from hscaffold.model.config.ai.tool.enums import AiToolScope
from hscaffold.model.lifecycle.root.roots import ScopeRoots
from hscaffold.model.managed.enums import ManagedFileKind
from hscaffold.model.managed.file.file import ManagedFile
from hscaffold.model.registry.enums import RegistryKind
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.registry.entry_point import EntryPointScanner
from hscaffold.registry.registry import Registry
from hscaffold.terminal.console.console import TerminalConsole
from tests.lifecycle.doctor.git.stand_in_host import StandInHost
from tests.lifecycle.echo import EchoAdapter
from tests.lifecycle.fixed_toolset import FixedToolset
from tests.lifecycle.tty import TtyProbe
from tests.registry.throw_away_package import ThrowAwayPackage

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


def held_resolver(site: Path) -> HostResolver:
    """Build a resolver whose Git host holds every scope it needs, so that no real host is called."""
    site.mkdir(parents=True, exist_ok=True)
    module = ModuleType("doctor_held_git_host")
    module.__dict__["Host"] = StandInHost.scenario("held")
    sys.modules[module.__name__] = module
    ThrowAwayPackage(site, "held-git-host").declare(
        RegistryKind.GIT_HOST.group, "github", "doctor_held_git_host:Host"
    ).declare(RegistryKind.GIT_HOST.group, "gitlab", "hscaffold.adapter.git.gitlab.gitlab:GitLabAdapter").install()
    return HostResolver(Registry(contracts=[GitHostAdapter.CONTRACT], scanner=EntryPointScanner(paths=[str(site)])))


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
        resolver=held_resolver(roots.project.parent / "git-site"),
    )
    return doctor, probe
