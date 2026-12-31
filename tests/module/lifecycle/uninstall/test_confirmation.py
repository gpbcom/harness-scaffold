from __future__ import annotations

import asyncio
from typing import Callable, List

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.managed.file.manifest.manifest import ManifestFile
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.uninstall.uninstall import Uninstall
from tests.module.lifecycle.uninstall.helpers import output_of, snapshot

EDITED = ".claude/rules/one.md"


def edit(roots: ScopeRoots) -> bytes:
    edited = b"# edited by hand\n"
    (roots.project / EDITED).write_bytes(edited)
    return edited


def manifest_paths(roots: ScopeRoots) -> List[str]:
    manifest = ManifestFile().read(roots.project)
    return [entry.path for entry in manifest.files] if manifest else []


class TestUninstallConfirmation:
    def test_with_no_terminal_and_no_yes_the_list_names_yes_and_nothing_is_removed(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        console = console_for("", interactive=False)
        before = snapshot(installed.project)
        code = asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console).uninstall())
        text = output_of(console)
        assert code == ExitCode.FAILURE
        assert "CLAUDE.md" in text
        assert "--yes" in text
        assert snapshot(installed.project) == before

    def test_a_declined_answer_removes_nothing_and_succeeds(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        console = console_for("n\n")
        before = snapshot(installed.project)
        code = asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console).uninstall())
        assert code == ExitCode.SUCCESS
        assert "Nothing removed." in output_of(console)
        assert snapshot(installed.project) == before

    def test_with_yes_no_question_is_asked(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        console = console_for("", interactive=False)
        code = asyncio.run(Uninstall(installed, AiToolScope.PROJECT, assume_yes=True, console=console).uninstall())
        assert code == ExitCode.SUCCESS
        assert "Remove these files?" not in output_of(console)
        assert not (installed.project / "CLAUDE.md").exists()

    def test_with_yes_a_hand_edited_file_is_kept_in_the_manifest_and_fails(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        edited = edit(installed)
        console = console_for("", interactive=False)
        code = asyncio.run(Uninstall(installed, AiToolScope.PROJECT, assume_yes=True, console=console).uninstall())
        assert code == ExitCode.FAILURE
        assert (installed.project / EDITED).read_bytes() == edited
        assert manifest_paths(installed) == [EDITED]
        assert not (installed.project / "CLAUDE.md").exists()
        assert EDITED in output_of(console)

    def test_a_hand_edited_file_confirmed_for_removal_is_backed_up_first(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        edited = edit(installed)
        console = console_for("y\ny\n")
        code = asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console).uninstall())
        assert code == ExitCode.SUCCESS
        assert not (installed.project / EDITED).exists()
        backups = [p for p in (installed.project / ".hscaffold" / "backups").rglob("*") if p.is_file()]
        assert [p.read_bytes() for p in backups] == [edited]
        assert "edited by hand" in output_of(console)

    def test_a_hand_edited_file_that_is_not_confirmed_is_kept_and_fails(
        self, installed: ScopeRoots, console_for: Callable[..., TerminalConsole]
    ) -> None:
        edited = edit(installed)
        code = asyncio.run(Uninstall(installed, AiToolScope.PROJECT, console=console_for("n\ny\n")).uninstall())
        assert code == ExitCode.FAILURE
        assert (installed.project / EDITED).read_bytes() == edited
        assert manifest_paths(installed) == [EDITED]
