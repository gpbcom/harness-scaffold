from __future__ import annotations

from pathlib import Path
from typing import Dict, List

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.file.enums import ManagedFileKind
from hscaffold.model.engine.managed.file.file import ManagedFile
from hscaffold.model.module.lifecycle.approval.change.change import RequiredChange
from hscaffold.model.module.lifecycle.approval.change.enums import ChangeCaller
from hscaffold.model.module.lifecycle.approval.change.set.set import RequiredChangeSet
from tests.module.lifecycle.tty import TtyProbe

ENGINE_VERSION = "1.0.0"
COMMAND = "adopt"
RULE_NAME = "no-print"
PACK_NAME = "python-ci"
HOOK_PATH = ".claude/hooks/no-print.py"
GIT_HOOK_PATH = ".githooks/pre-commit"
WORKFLOW_PATH = ".github/workflows/python-ci.yml"
HOOK_TEXT = "# hook of no-print\nprint('checked')\n"
GIT_HOOK_TEXT = "#!/bin/sh\nhscaffold check\n"
WORKFLOW_TEXT = "name: python-ci\non: push\n"


def a_change(
    path: str, content: str, kind: ManagedFileKind, summary: str, caller: str, caller_kind: ChangeCaller
) -> RequiredChange:
    return RequiredChange(
        file=ManagedFile(path=path, tool="claude-code", kind=kind, template=f"required/{path}.j2"),
        content=content,
        summary=summary,
        caller=caller,
        caller_kind=caller_kind,
    )


def rule_set() -> RequiredChangeSet:
    """The change set a new rule calls for: a hook file and a Git hook."""
    return RequiredChangeSet(
        changes=[
            a_change(HOOK_PATH, HOOK_TEXT, ManagedFileKind.HOOK, "Run the check", RULE_NAME, ChangeCaller.RULE),
            a_change(
                GIT_HOOK_PATH, GIT_HOOK_TEXT, ManagedFileKind.HOOK, "Check before commit", RULE_NAME, ChangeCaller.RULE
            ),
        ]
    )


def pack_set() -> RequiredChangeSet:
    """The change set a new pack calls for: a CI job."""
    return RequiredChangeSet(
        changes=[
            a_change(
                WORKFLOW_PATH, WORKFLOW_TEXT, ManagedFileKind.CI, "Run the pack in CI", PACK_NAME, ChangeCaller.PACK
            )
        ]
    )


def console_for(answers: str = "", interactive: bool = True) -> TerminalConsole:
    return TerminalConsole(probe=TtyProbe(answers=answers, interactive=interactive))


def output_of(console: TerminalConsole) -> str:
    """Everything the console wrote to its in-memory stream."""
    probe = console.probe
    assert isinstance(probe, TtyProbe)
    return probe.output.getvalue()


def files_of(root: Path) -> Dict[str, bytes]:
    """Every file below root with its bytes."""
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}


def manifest_paths(root: Path) -> List[str]:
    manifest = ManifestFile().read(root)
    return sorted(entry.path for entry in manifest.files) if manifest else []


def manifest_location(root: Path) -> str:
    return ManifestFile().location(root).relative_to(root).as_posix()


def expected_files(changes: RequiredChangeSet) -> Dict[str, bytes]:
    return {change.file.path: change.content.encode("utf-8") for change in changes.changes}


def written_since(before: Dict[str, bytes], root: Path) -> Dict[str, bytes]:
    """The files added or changed in root since the snapshot, with their bytes."""
    after = files_of(root)
    return {path: data for path, data in after.items() if before.get(path) != data}
