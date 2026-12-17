from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.init.resume.exception import SESetupResumeConfigChanged, SESetupResumeStateDamaged
from hscaffold.module.setup.init.resume.interruption.interruption import SetupInterruption
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.init.resume.conftest import needs_git


def snapshot(root: Path) -> Dict[str, bytes]:
    return {path.relative_to(root).as_posix(): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}


def interruption(
    roots: ScopeRoots, answers: str = "", interactive: bool = True, config_given: bool = False
) -> Tuple[SetupInterruption, TtyProbe]:
    probe = TtyProbe(answers, interactive)
    console = TerminalConsole(probe=probe)
    return SetupInterruption(roots, engine_version="0.1.0", config_given=config_given, console=console), probe


class TestSetupInterruption:
    def test_an_empty_folder_has_no_pending_setup_and_nothing_happens(self, roots: ScopeRoots) -> None:
        roots.project.mkdir(parents=True)
        subject, probe = interruption(roots)
        assert subject.pending() is False
        assert asyncio.run(subject.resume()) is None
        assert probe.output.getvalue() == ""
        assert list(roots.project.iterdir()) == []

    @needs_git
    def test_an_interrupted_setup_is_resumed_on_a_yes(self, roots: ScopeRoots, interrupted: Path) -> None:
        subject, probe = interruption(roots, answers="y\n")
        assert subject.pending() is True
        assert asyncio.run(subject.resume()) == ExitCode.SUCCESS
        text = probe.output.getvalue()
        assert "Resuming a setup that stopped at step" in text
        assert "already done, skipped" in text
        assert "Setup finished" in text
        assert not (interrupted / ".hscaffold" / "setup.json").exists()

    @needs_git
    @pytest.mark.parametrize(("config_given", "interactive"), [(True, True), (False, False)])
    def test_no_question_is_read_with_a_given_config_or_without_a_terminal(
        self, roots: ScopeRoots, interrupted: Path, config_given: bool, interactive: bool
    ) -> None:
        subject, probe = interruption(roots, answers="n\n", interactive=interactive, config_given=config_given)
        assert asyncio.run(subject.resume()) == ExitCode.SUCCESS
        text = probe.output.getvalue()
        assert "Resume the setup?" not in text
        assert "Setup finished" in text

    def test_a_no_answer_ends_with_success_and_changes_no_file(self, roots: ScopeRoots, interrupted: Path) -> None:
        before = snapshot(interrupted)
        subject, _ = interruption(roots, answers="n\n")
        assert asyncio.run(subject.resume()) == ExitCode.SUCCESS
        assert snapshot(interrupted) == before

    def test_a_harness_file_changed_since_the_stop_is_refused_and_no_file_changes(
        self, roots: ScopeRoots, interrupted: Path
    ) -> None:
        path = interrupted / "harness.yaml"
        path.write_text(path.read_text(encoding="utf-8") + "\n# edited\n", encoding="utf-8")
        before = snapshot(interrupted)
        subject, _ = interruption(roots, answers="y\n")
        with pytest.raises(SESetupResumeConfigChanged):
            asyncio.run(subject.resume())
        assert snapshot(interrupted) == before

    def test_a_harness_file_removed_since_the_stop_is_refused_and_no_file_changes(
        self, roots: ScopeRoots, interrupted: Path
    ) -> None:
        (interrupted / "harness.yaml").unlink()
        before = snapshot(interrupted)
        subject, probe = interruption(roots, answers="y\n")
        with pytest.raises(SESetupResumeConfigChanged):
            asyncio.run(subject.resume())
        assert snapshot(interrupted) == before
        assert probe.output.getvalue() == ""

    def test_a_damaged_state_file_is_refused(self, roots: ScopeRoots, interrupted: Path) -> None:
        (interrupted / ".hscaffold" / "setup.json").write_text("{not json", encoding="utf-8")
        subject, _ = interruption(roots, answers="y\n")
        with pytest.raises(SESetupResumeStateDamaged):
            asyncio.run(subject.resume())
