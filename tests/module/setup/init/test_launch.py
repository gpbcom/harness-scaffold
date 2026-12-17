from __future__ import annotations

import asyncio
import shutil
import signal
import sys
from pathlib import Path

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.setup.exception import SESetupNoTerminalError
from hscaffold.module.setup.generation.sequence.plan.plan import SetupPlan
from hscaffold.module.setup.generation.sequence.sequence import SetupSequence
from hscaffold.module.setup.init.init import SetupLaunch
from hscaffold.module.setup.init.replay.exception import (
    SESetupReplayConfigElsewhereError,
    SESetupReplayUnknownNameError,
)
from hscaffold.module.setup.init.resume.exception import SESetupResumeStateDamaged
from tests.module.setup.helpers import tree
from tests.module.setup.init.stdin_watch import StdinWatch
from tests.module.setup.scripted_runner import ScriptedStepRunner

COBOL_CONFIG = (
    "project:\n"
    "  name: demo\n"
    "languages:\n"
    "  - id: cobol\n"
    "git:\n"
    "  host: plain\n"
    "project-management:\n"
    "  tool: none\n"
    "ai-tools: []\n"
)

SMALL_CONFIG = (
    "project:\n"
    "  name: demo\n"
    "languages: []\n"
    "git:\n"
    "  host: plain\n"
    "project-management:\n"
    "  tool: none\n"
    "ai-tools:\n"
    "- id: claude-code\n"
    "  scope: project\n"
)

needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="git is not on the PATH")


def interrupted_folder(folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    config = folder / "harness.yaml"
    config.write_text(SMALL_CONFIG, encoding="utf-8")
    steps = SetupPlan().steps(HarnessConfigFile().load(config))
    SetupSequence(folder, ScriptedStepRunner()).begin(steps, "0.1.0")
    return config


def write_cobol_config(folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "harness.yaml"
    path.write_text(COBOL_CONFIG, encoding="utf-8")
    return path


class TestSetupLaunch:
    def test_no_config_starts_the_wizard_which_refuses_without_a_terminal(self, tmp_path: Path) -> None:
        before = tree(tmp_path)

        with pytest.raises(SESetupNoTerminalError):
            asyncio.run(SetupLaunch(tmp_path, None, "0.1.0").launch())

        assert tree(tmp_path) == before

    def test_a_config_in_another_folder_is_refused(self, tmp_path: Path) -> None:
        folder = tmp_path / "project"
        folder.mkdir()
        config = write_cobol_config(tmp_path / "elsewhere")
        folder_before = tree(folder)
        elsewhere_before = tree(config.parent)

        with pytest.raises(SESetupReplayConfigElsewhereError):
            asyncio.run(SetupLaunch(folder, config, "0.1.0").launch())

        assert tree(folder) == folder_before
        assert tree(config.parent) == elsewhere_before

    def test_a_replay_with_an_unknown_language_names_it_and_asks_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        config = write_cobol_config(tmp_path)
        watch = StdinWatch()
        monkeypatch.setattr(sys, "stdin", watch)

        with pytest.raises(SESetupReplayUnknownNameError) as raised:
            asyncio.run(SetupLaunch(tmp_path, config, "0.1.0").launch())

        assert "languages" in str(raised.value)
        assert "cobol" in str(raised.value)
        assert sorted(tree(tmp_path)) == ["harness.yaml"]
        assert watch.reads == 0

    def test_the_folder_defaults_to_the_working_folder_and_a_relative_path_is_read_from_it(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        write_cobol_config(tmp_path)
        monkeypatch.chdir(tmp_path)

        with pytest.raises(SESetupReplayUnknownNameError):
            asyncio.run(SetupLaunch(None, Path("harness.yaml"), "0.1.0").launch())

    def test_the_folder_is_the_working_folder_when_none_is_given(self) -> None:
        assert SetupLaunch(None, None, "").folder == Path.cwd()

    @needs_git
    def test_an_interrupted_setup_is_resumed_with_its_config_and_no_terminal(self, tmp_path: Path) -> None:
        config = interrupted_folder(tmp_path)
        state = tmp_path / ".hscaffold" / "setup.json"
        assert state.is_file()

        code = asyncio.run(SetupLaunch(tmp_path, config, "0.1.0").launch())

        assert code is ExitCode.SUCCESS
        assert not state.exists()

    @needs_git
    def test_an_interrupted_setup_is_resumed_with_no_config_and_no_terminal(self, tmp_path: Path) -> None:
        interrupted_folder(tmp_path)

        code = asyncio.run(SetupLaunch(tmp_path, None, "0.1.0").launch())

        assert code is ExitCode.SUCCESS
        assert not (tmp_path / ".hscaffold" / "setup.json").exists()

    def test_a_damaged_state_is_refused_before_anything_is_written(self, tmp_path: Path) -> None:
        interrupted_folder(tmp_path)
        (tmp_path / ".hscaffold" / "setup.json").write_text('{"steps": [\n  oops\n', encoding="utf-8")
        before = tree(tmp_path)

        with pytest.raises(SESetupResumeStateDamaged):
            asyncio.run(SetupLaunch(tmp_path, None, "0.1.0").launch())

        assert tree(tmp_path) == before

    def test_an_empty_folder_with_no_terminal_and_no_config_writes_nothing(self, tmp_path: Path) -> None:
        with pytest.raises(SESetupNoTerminalError):
            asyncio.run(SetupLaunch(tmp_path, None, "0.1.0").launch())

        assert tree(tmp_path) == {}

    def test_ctrl_c_raises_keyboard_interrupt_during_the_launch(self, tmp_path: Path) -> None:
        async def default_handler_after_the_launch() -> bool:
            with pytest.raises(SESetupNoTerminalError):
                await SetupLaunch(tmp_path, None, "0.1.0").launch()
            return signal.getsignal(signal.SIGINT) is signal.default_int_handler

        assert asyncio.run(default_handler_after_the_launch()) is True
