from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.setup.generation.sequence.exception import SESetupSequenceStepFailed
from hscaffold.module.setup.generation.sequence.sequence import SetupSequence
from hscaffold.module.setup.init.resume.enums import ResumeOutcome
from hscaffold.module.setup.init.resume.exception import (
    SESetupResumeConfigChanged,
    SESetupResumeFinished,
    SESetupResumeStateDamaged,
)
from hscaffold.module.setup.init.resume.resume import SetupResume
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.helpers import setup_steps, tree, write_config
from tests.module.setup.scripted_runner import ScriptedStepRunner

THIRD = "module:tickets"


def interrupt(root: Path, runner: ScriptedStepRunner) -> None:
    sequence = SetupSequence(root)
    state = sequence.begin(setup_steps(), "1.0.0")
    with pytest.raises(KeyboardInterrupt):
        asyncio.run(sequence.play(state, runner))


def fail(root: Path, runner: ScriptedStepRunner) -> None:
    sequence = SetupSequence(root)
    state = sequence.begin(setup_steps(), "1.0.0")
    with pytest.raises(SESetupSequenceStepFailed):
        asyncio.run(sequence.play(state, runner))


def resumer(
    root: Path, answers: str = "", interactive: bool = True, config_given: bool = False
) -> Tuple[SetupResume, TtyProbe]:
    probe = TtyProbe(answers, interactive)
    console = TerminalConsole(probe=probe)
    roots = ScopeRoots(project=root, home=root.parent / "home")
    return SetupResume(roots, engine_version="1.0.0", config_given=config_given, console=console), probe


def reference(tmp_path: Path) -> Path:
    root = tmp_path / "expected"
    root.mkdir()
    write_config(root)
    sequence = SetupSequence(root)
    asyncio.run(sequence.play(sequence.begin(setup_steps(), "1.0.0"), ScriptedStepRunner()))
    return root


def project(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    root.mkdir()
    write_config(root)
    return root


class TestResumePlay:
    def test_a_killed_run_skips_the_finished_steps_and_ends_like_an_uninterrupted_run(self, tmp_path: Path) -> None:
        expected = reference(tmp_path)
        root = project(tmp_path)
        interrupt(root, ScriptedStepRunner(kill_at=THIRD))
        runner = ScriptedStepRunner()
        resume, _ = resumer(root)
        assert asyncio.run(resume.play(runner)) is ResumeOutcome.RESUMED
        assert runner.performed == [THIRD, "harness:claude-code:project", "verify"]
        assert tree(root) == tree(expected)

    def test_a_step_killed_half_way_is_rerun_from_its_start(self, tmp_path: Path) -> None:
        expected = reference(tmp_path)
        root = project(tmp_path)
        interrupt(root, ScriptedStepRunner(kill_at=THIRD))
        runner = ScriptedStepRunner()
        resume, _ = resumer(root)
        asyncio.run(resume.play(runner))
        assert runner.performed[0] == THIRD
        assert tree(root) == tree(expected)

    def test_a_step_that_wrote_its_files_but_was_not_recorded_is_rerun_with_the_same_bytes(
        self, tmp_path: Path
    ) -> None:
        expected = reference(tmp_path)
        root = project(tmp_path)
        interrupt(root, ScriptedStepRunner(kill_at=THIRD, kill_after_files=True))
        runner = ScriptedStepRunner()
        resume, _ = resumer(root)
        asyncio.run(resume.play(runner))
        assert runner.performed[0] == THIRD
        assert tree(root) == tree(expected)

    def test_a_failed_step_is_rerun_on_resume(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        fail(root, ScriptedStepRunner(fail_at=THIRD))
        runner = ScriptedStepRunner()
        resume, _ = resumer(root)
        assert asyncio.run(resume.play(runner)) is ResumeOutcome.RESUMED
        assert runner.performed[0] == THIRD

    def test_a_step_that_fails_again_ends_the_resume_with_exit_code_one(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        fail(root, ScriptedStepRunner(fail_at=THIRD))
        resume, _ = resumer(root)
        with pytest.raises(SESetupSequenceStepFailed) as raised:
            asyncio.run(resume.play(ScriptedStepRunner(fail_at=THIRD)))
        assert raised.value.exit_code is ExitCode.FAILURE

    def test_the_state_is_removed_at_the_end(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        interrupt(root, ScriptedStepRunner(kill_at=THIRD))
        assert (root / ".hscaffold" / "setup.json").exists()
        resume, _ = resumer(root)
        asyncio.run(resume.play(ScriptedStepRunner()))
        assert not (root / ".hscaffold" / "setup.json").exists()

    def test_no_state_and_no_manifest_gives_no_setup_and_changes_nothing(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        before = tree(root)
        resume, _ = resumer(root)
        assert asyncio.run(resume.play(ScriptedStepRunner())) is ResumeOutcome.NO_SETUP
        assert tree(root) == before

    def test_a_finished_setup_is_refused_and_no_file_changes(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        manifest = root / ".hscaffold" / "manifest.json"
        manifest.parent.mkdir(parents=True, exist_ok=True)
        manifest.write_text("{}\n", encoding="utf-8")
        before = tree(root)
        runner = ScriptedStepRunner()
        resume, _ = resumer(root)
        with pytest.raises(SESetupResumeFinished):
            asyncio.run(resume.play(runner))
        assert tree(root) == before
        assert runner.performed == []

    def test_an_edited_harness_yaml_stops_the_run_and_names_the_file(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        interrupt(root, ScriptedStepRunner(kill_at=THIRD))
        config = root / "harness.yaml"
        config.write_text(config.read_text(encoding="utf-8") + "edited-key: true\n", encoding="utf-8")
        before = tree(root)
        runner = ScriptedStepRunner()
        resume, _ = resumer(root)
        with pytest.raises(SESetupResumeConfigChanged) as raised:
            asyncio.run(resume.play(runner))
        assert "harness.yaml" in raised.value.cause
        assert tree(root) == before
        assert runner.performed == []

    def test_a_missing_harness_yaml_stops_the_run(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        interrupt(root, ScriptedStepRunner(kill_at=THIRD))
        (root / "harness.yaml").unlink()
        resume, _ = resumer(root)
        with pytest.raises(SESetupResumeConfigChanged):
            asyncio.run(resume.play(ScriptedStepRunner()))

    def test_a_state_that_is_not_json_stops_the_run_and_names_the_file_and_the_line(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        state = root / ".hscaffold" / "setup.json"
        state.parent.mkdir(parents=True, exist_ok=True)
        state.write_text('{"steps": [\n  oops\n', encoding="utf-8")
        before = tree(root)
        runner = ScriptedStepRunner()
        resume, _ = resumer(root)
        with pytest.raises(SESetupResumeStateDamaged) as raised:
            asyncio.run(resume.play(runner))
        assert "setup.json" in raised.value.cause
        assert "line" in raised.value.cause
        assert tree(root) == before
        assert runner.performed == []

    def test_the_answer_no_declines_and_changes_nothing(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        interrupt(root, ScriptedStepRunner(kill_at=THIRD))
        before = tree(root)
        runner = ScriptedStepRunner()
        resume, probe = resumer(root, answers="n\n")
        assert asyncio.run(resume.play(runner)) is ResumeOutcome.DECLINED
        assert "Nothing was changed." in probe.output.getvalue()
        assert tree(root) == before
        assert runner.performed == []

    def test_an_empty_answer_on_an_interactive_console_resumes(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        interrupt(root, ScriptedStepRunner(kill_at=THIRD))
        resume, probe = resumer(root, answers="\n")
        assert asyncio.run(resume.play(ScriptedStepRunner())) is ResumeOutcome.RESUMED
        assert "Resume the setup?" in probe.output.getvalue()

    def test_a_console_without_a_terminal_resumes_without_a_question(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        interrupt(root, ScriptedStepRunner(kill_at=THIRD))
        resume, probe = resumer(root, interactive=False)
        assert asyncio.run(resume.play(ScriptedStepRunner())) is ResumeOutcome.RESUMED
        assert "Resume the setup?" not in probe.output.getvalue()

    def test_the_config_option_resumes_without_a_question_on_an_interactive_console(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        interrupt(root, ScriptedStepRunner(kill_at=THIRD))
        resume, probe = resumer(root, answers="n\n", config_given=True)
        assert asyncio.run(resume.play(ScriptedStepRunner())) is ResumeOutcome.RESUMED
        assert "Resume the setup?" not in probe.output.getvalue()

    def test_show_prints_the_resume_state_of_each_step(self, tmp_path: Path) -> None:
        root = project(tmp_path)
        interrupt(root, ScriptedStepRunner(kill_at=THIRD))
        resume, probe = resumer(root)
        state = resume.find()
        assert state is not None
        resume.show(state)
        lines: List[str] = probe.output.getvalue().splitlines()
        assert any("Resuming a setup that stopped at step 3." in line for line in lines)
        assert any("1 Git repository: already done, skipped." in line for line in lines)
        assert any("3 " in line and ": will run." in line for line in lines)
