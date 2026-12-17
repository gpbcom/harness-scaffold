from __future__ import annotations

import asyncio
from datetime import UTC, datetime
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

import pytest

from hscaffold.core.file.text.digest.digest import ContentDigest
from hscaffold.core.file.text.write import AtomicWrite
from hscaffold.model.module.setup.state.state import SetupState
from hscaffold.model.module.setup.step.enums import SetupStepState
from hscaffold.model.module.setup.step.step import SetupStep
from hscaffold.module.setup.generation.sequence.exception import (
    SESetupSequenceConfigUnreadable,
    SESetupSequenceStepFailed,
)
from hscaffold.module.setup.generation.sequence.sequence import SetupSequence
from hscaffold.module.setup.generation.sequence.state.state import SetupStateFile
from tests.module.setup.generation.sequence.state_reading_runner import StateReadingRunner
from tests.module.setup.helpers import setup_steps, tree, write_config
from tests.module.setup.scripted_runner import ScriptedStepRunner

FIXED = datetime(2026, 12, 3, 10, 0, 0, tzinfo=UTC)


class TestSetupSequence:
    def started(
        self, root: Path, runner: ScriptedStepRunner, clock: Optional[Callable[[], datetime]] = None
    ) -> Tuple[SetupSequence, SetupState]:
        write_config(root)
        sequence = SetupSequence(root, runner, clock)
        return sequence, sequence.begin(setup_steps(), "0.1.0")

    def uninterrupted(self, root: Path) -> Dict[str, bytes]:
        sequence, state = self.started(root, ScriptedStepRunner())
        asyncio.run(sequence.play(state))
        return tree(root)

    def test_begin_saves_a_state_with_the_config_hash_and_pending_steps(self, tmp_path: Path) -> None:
        _, state = self.started(tmp_path, ScriptedStepRunner())
        saved = SetupStateFile().read(tmp_path)
        assert saved is not None
        assert saved.config_hash == ContentDigest().of_file(tmp_path / "harness.yaml")
        assert state.config_hash == saved.config_hash
        assert [step.state for step in saved.ordered_steps()] == [SetupStepState.PENDING] * 5

    def test_begin_without_harness_yaml_is_refused(self, tmp_path: Path) -> None:
        sequence = SetupSequence(tmp_path, ScriptedStepRunner())
        with pytest.raises(SESetupSequenceConfigUnreadable):
            sequence.begin(setup_steps(), "0.1.0")

    def test_an_uninterrupted_play_performs_the_five_steps_and_removes_the_state(self, tmp_path: Path) -> None:
        runner = ScriptedStepRunner()
        sequence, state = self.started(tmp_path, runner)
        final = asyncio.run(sequence.play(state))
        assert runner.performed == [
            "git-init",
            "skeleton:python",
            "module:tickets",
            "harness:claude-code:project",
            "verify",
        ]
        assert final.is_complete()
        files = tree(tmp_path)
        assert files["pyproject.toml"] == b"skeleton:python pyproject.toml\n"
        assert files["CLAUDE.md"] == b"harness:claude-code:project CLAUDE.md\n"
        assert ".hscaffold/setup.json" not in files
        assert not (tmp_path / ".hscaffold").exists()

    def test_a_kill_during_a_step_leaves_it_running_and_the_next_play_resumes_there(self, tmp_path: Path) -> None:
        expected = self.uninterrupted(tmp_path / "reference")
        root = tmp_path / "killed"
        sequence, state = self.started(root, ScriptedStepRunner(kill_at="module:tickets"))
        with pytest.raises(KeyboardInterrupt):
            asyncio.run(sequence.play(state))
        saved = SetupStateFile().read(root)
        assert saved is not None
        assert [step.state for step in saved.ordered_steps()][:3] == [
            SetupStepState.DONE,
            SetupStepState.DONE,
            SetupStepState.RUNNING,
        ]
        leftover = AtomicWrite().temporary_path(root / "docs/tickets/README.md")
        assert leftover.exists()
        runner = ScriptedStepRunner()
        asyncio.run(SetupSequence(root, runner).play(saved))
        assert runner.performed == ["module:tickets", "harness:claude-code:project", "verify"]
        assert not leftover.exists()
        assert tree(root) == expected

    def test_a_kill_after_the_files_are_written_runs_the_step_again(self, tmp_path: Path) -> None:
        expected = self.uninterrupted(tmp_path / "reference")
        root = tmp_path / "killed"
        sequence, state = self.started(root, ScriptedStepRunner(kill_at="module:tickets", kill_after_files=True))
        with pytest.raises(KeyboardInterrupt):
            asyncio.run(sequence.play(state))
        saved = SetupStateFile().read(root)
        assert saved is not None
        runner = ScriptedStepRunner()
        asyncio.run(SetupSequence(root, runner).play(saved))
        assert runner.performed[0] == "module:tickets"
        assert tree(root) == expected

    def test_a_failure_is_recorded_with_its_cause_and_raised(self, tmp_path: Path) -> None:
        sequence, state = self.started(tmp_path, ScriptedStepRunner(fail_at="module:tickets"))
        with pytest.raises(SESetupSequenceStepFailed) as raised:
            asyncio.run(sequence.play(state))
        assert raised.value.EXIT_CODE == 1
        assert "Tickets module" in raised.value.cause
        assert "Cannot write docs/tickets/README.md." in raised.value.cause
        assert raised.value.action == "Fix the permission, then run hscaffold init again."
        saved = SetupStateFile().read(tmp_path)
        assert saved is not None
        steps = saved.ordered_steps()
        assert [step.state for step in steps][:3] == [SetupStepState.DONE, SetupStepState.DONE, SetupStepState.FAILED]
        assert steps[2].reason == "Cannot write docs/tickets/README.md."
        assert not [path for path in tree(tmp_path) if path.endswith(AtomicWrite.TEMPORARY_SUFFIX)]

    def test_a_skipped_step_is_recorded_and_not_performed_again(self, tmp_path: Path) -> None:
        runner = ScriptedStepRunner(skip={"git-init": "Already a Git repository."}, kill_at="verify")
        sequence, state = self.started(tmp_path, runner)
        with pytest.raises(KeyboardInterrupt):
            asyncio.run(sequence.play(state))
        saved = SetupStateFile().read(tmp_path)
        assert saved is not None
        first = saved.ordered_steps()[0]
        assert first.state == SetupStepState.SKIPPED
        assert first.reason == "Already a Git repository."
        later = ScriptedStepRunner()
        asyncio.run(SetupSequence(tmp_path, later).play(saved))
        assert later.performed == ["verify"]

    def test_a_step_is_running_in_the_saved_state_while_it_is_performed(self, tmp_path: Path) -> None:
        write_config(tmp_path)
        runner = StateReadingRunner(tmp_path)
        sequence = SetupSequence(tmp_path, runner)
        asyncio.run(sequence.play(sequence.begin(setup_steps(), "0.1.0")))
        assert set(runner.seen.values()) == {SetupStepState.RUNNING}
        assert len(runner.seen) == 5

    def test_a_fixed_clock_gives_the_started_at_and_ended_at_written(self, tmp_path: Path) -> None:
        runner = ScriptedStepRunner(fail_at="module:tickets")
        sequence, state = self.started(tmp_path, runner, lambda: FIXED)
        with pytest.raises(SESetupSequenceStepFailed):
            asyncio.run(sequence.play(state))
        saved = SetupStateFile().read(tmp_path)
        assert saved is not None
        steps: List[SetupStep] = saved.ordered_steps()
        assert steps[0].started_at == FIXED
        assert steps[0].ended_at == FIXED
        assert steps[2].started_at == FIXED
        assert steps[2].ended_at == FIXED
