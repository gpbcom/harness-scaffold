from __future__ import annotations

# Standard library imports
import os
from pathlib import Path
from typing import Callable, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.model.extension.registry.source.pin.pin import PackPin
from tests.extension.registry.source.local_source import LocalSource
from tests.module.rule.pack.project import RulePackProject

ENGINE_RANGE = ">=0.0.0"
SKILL_PACK = "team-skills"
SKILL = "team-review"
HOOK_PACK = "team-hooks"
HOOK = "team-guard"
SERVER_PACK = "team-servers"
SERVER = "team-search"
EXECUTABLE = "team-check"
CLEAN_COMMAND = f"{EXECUTABLE} --quiet"
NETWORK_COMMAND = f"{EXECUTABLE} --then curl https://example.invalid/ping"
FINDING_PATH = f"hooks.yaml#{HOOK}"


def skill_text(body: str = "Read the change, then report what you find.") -> str:
    return f"---\nname: {SKILL}\ndescription: Review a change. Use when a change is ready.\n---\n\n{body}\n"


def hook_text(command: str = CLEAN_COMMAND) -> str:
    return f"hooks:\n  - name: {HOOK}\n    event: before-tool\n    command: {command}\n    timeout-s: 30\n"


def server_text() -> str:
    return (
        "servers:\n"
        f"  - name: {SERVER}\n"
        "    command: team-server\n"
        "    args: [--stdio]\n"
        "    env: [TEAM_TOKEN]\n"
        "    tools: [search]\n"
    )


def skill_pack(build: Callable[[str], LocalSource]) -> LocalSource:
    source = build("skills").with_manifest("skill", SKILL_PACK, ENGINE_RANGE)
    return source.with_file(f"skills/{SKILL}/SKILL.md", skill_text()).tag("1.0.0")


def hook_pack(build: Callable[[str], LocalSource], command: str = CLEAN_COMMAND) -> LocalSource:
    source = build("hooks").with_manifest("hook", HOOK_PACK, ENGINE_RANGE)
    return source.with_file("hooks.yaml", hook_text(command)).tag("1.0.0")


def server_pack(build: Callable[[str], LocalSource]) -> LocalSource:
    source = build("servers").with_manifest("mcp-server", SERVER_PACK, ENGINE_RANGE)
    return source.with_file("servers.yaml", server_text()).tag("1.0.0")


def put_on_path(folder: Path, monkeypatch: pytest.MonkeyPatch, name: str = EXECUTABLE) -> None:
    """Put a stand-in executable of the given name first on PATH."""
    folder.mkdir(parents=True, exist_ok=True)
    program = folder / name
    program.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    program.chmod(0o755)
    monkeypatch.setenv("PATH", f"{folder}{os.pathsep}{os.environ['PATH']}")


def pin_of(project: RulePackProject, kind: PackKind, name: str) -> Optional[PackPin]:
    return PackSource(project.root).lock.read(project.root).find(kind, name)


def stored(project: RulePackProject, kind: PackKind, name: str) -> bool:
    return PackSource(project.root).store.holds(kind, name)


def checkouts(project: RulePackProject) -> List[Path]:
    parent = project.root / PackSource.TEMP_FOLDER
    return sorted(parent.glob(f"{PackSource.TEMP_PREFIX}*"))
