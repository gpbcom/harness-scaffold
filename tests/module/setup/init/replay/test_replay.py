from __future__ import annotations

import asyncio
import io
import logging
import shutil
from pathlib import Path
from typing import Callable, Dict, Tuple, Type

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.harness.config.exception import (
    SEHarnessConfigCredential,
    SEHarnessConfigMissingKey,
    SEHarnessConfigUnknownKey,
    SEInvalidHarnessConfigException,
)
from hscaffold.module.setup.exception import SESetupFolderHoldsProjectError
from hscaffold.module.setup.init.replay.exception import (
    SESetupReplayConfigElsewhereError,
    SESetupReplayCredentialError,
    SESetupReplayFileError,
    SESetupReplayUnknownNameError,
)
from hscaffold.module.setup.init.replay.replay import SetupReplay

TOKEN = "ghp_" + "abcdefghijklmnopqrstuvwxyzABCDEFGHIJ"
needs_git = pytest.mark.skipif(shutil.which("git") is None, reason="Git is not installed")


def snapshot(folder: Path) -> Dict[str, Tuple[bytes, int]]:
    return {
        str(path.relative_to(folder)): (path.read_bytes(), path.stat().st_mtime_ns)
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


class TestSetupReplay:
    @pytest.fixture
    def replay(self, project: Path, home: Path, console: TerminalConsole) -> SetupReplay:
        return SetupReplay(project, project / "harness.yaml", home=home, console=console, engine_version="0.1.0")

    @needs_git
    def test_a_valid_file_is_replayed_without_a_question(
        self,
        replay: SetupReplay,
        project: Path,
        output: io.StringIO,
        write_config: Callable[..., Path],
    ) -> None:
        write_config()
        assert asyncio.run(replay.replay()) == ExitCode.SUCCESS
        text = output.getvalue()
        assert "Summary" in text
        assert "Will write" in text
        assert text.index("Will write") < text.index("Generating")
        assert "\x1b" not in text
        assert "Write these files?" not in text
        assert (project / "CLAUDE.md").is_file()
        assert (project / ".hscaffold" / "manifest.json").is_file()

    @needs_git
    def test_the_output_ends_on_the_done_screen(
        self, replay: SetupReplay, output: io.StringIO, write_config: Callable[..., Path]
    ) -> None:
        write_config()
        asyncio.run(replay.replay())
        assert "Setup finished" in output.getvalue().split("Generating", 1)[1]

    @needs_git
    def test_a_second_replay_does_nothing_and_says_so(
        self,
        replay: SetupReplay,
        project: Path,
        output: io.StringIO,
        write_config: Callable[..., Path],
    ) -> None:
        config_path = write_config()
        asyncio.run(replay.replay())
        before = snapshot(project)
        output.truncate(0)
        output.seek(0)
        assert asyncio.run(replay.replay()) == ExitCode.SUCCESS
        assert SetupReplay.ALREADY_SET_UP.format(path=config_path.resolve()) in output.getvalue()
        assert snapshot(project) == before

    def test_a_config_path_in_another_folder_is_refused(
        self, project: Path, home: Path, tmp_path: Path, console: TerminalConsole, valid_text: str
    ) -> None:
        elsewhere = tmp_path / "elsewhere"
        elsewhere.mkdir()
        (elsewhere / "harness.yaml").write_text(valid_text, encoding="utf-8")
        other = SetupReplay(project, elsewhere / "harness.yaml", home=home, console=console, engine_version="0.1.0")
        with pytest.raises(SESetupReplayConfigElsewhereError):
            asyncio.run(other.replay())
        assert list(project.iterdir()) == []
        assert [path.name for path in elsewhere.iterdir()] == ["harness.yaml"]

    def test_a_missing_file_is_a_usage_error_naming_the_path(self, replay: SetupReplay, project: Path) -> None:
        with pytest.raises(SESetupReplayFileError) as raised:
            asyncio.run(replay.replay())
        assert str(project / "harness.yaml") in str(raised.value)
        assert raised.value.exit_code == ExitCode.USAGE

    def test_a_file_that_is_not_yaml_names_its_line(
        self, replay: SetupReplay, write_config: Callable[..., Path]
    ) -> None:
        write_config("project:\n  name: demo\n bad: [unclosed\n")
        with pytest.raises(SESetupReplayFileError) as raised:
            asyncio.run(replay.replay())
        assert "line" in str(raised.value).lower()
        assert raised.value.exit_code == ExitCode.USAGE

    @pytest.mark.parametrize(
        ("old", "new", "error", "field"),
        [
            ("modules:", "bogus: 1\nmodules:", SEHarnessConfigUnknownKey, "bogus"),
            ("host: github", "host: svn", SEInvalidHarnessConfigException, "host"),
            ("languages:\n- python\n", "", SEHarnessConfigMissingKey, "languages"),
        ],
        ids=["unknown-key", "invalid-value", "missing-languages"],
    )
    def test_an_invalid_file_exits_2_and_generates_nothing(
        self,
        replay: SetupReplay,
        project: Path,
        valid_text: str,
        write_config: Callable[..., Path],
        output: io.StringIO,
        old: str,
        new: str,
        error: Type[SEInvalidHarnessConfigException],
        field: str,
    ) -> None:
        write_config(valid_text.replace(old, new))
        before = snapshot(project)
        with pytest.raises(error) as raised:
            asyncio.run(replay.replay())
        assert field in str(raised.value)
        assert raised.value.exit_code == ExitCode.USAGE
        assert snapshot(project) == before
        assert "Generating" not in output.getvalue()

    def test_an_unknown_language_is_refused_naming_the_field_and_the_value(
        self,
        replay: SetupReplay,
        project: Path,
        valid_text: str,
        write_config: Callable[..., Path],
        output: io.StringIO,
    ) -> None:
        write_config(valid_text.replace("- python", "- cobol"))
        before = snapshot(project)
        with pytest.raises(SESetupReplayUnknownNameError) as raised:
            asyncio.run(replay.replay())
        assert "languages" in str(raised.value)
        assert "cobol" in str(raised.value)
        assert raised.value.exit_code == ExitCode.USAGE
        assert snapshot(project) == before
        assert "Generating" not in output.getvalue()

    def test_a_token_in_the_description_is_refused_and_never_echoed(
        self,
        replay: SetupReplay,
        project: Path,
        valid_text: str,
        write_config: Callable[..., Path],
        output: io.StringIO,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        write_config(valid_text.replace("A demo project.", TOKEN))
        before = snapshot(project)
        caplog.set_level(logging.DEBUG)
        with pytest.raises(SESetupReplayCredentialError) as raised:
            asyncio.run(replay.replay())
        assert "project.description" in str(raised.value)
        assert TOKEN not in str(raised.value)
        assert TOKEN not in output.getvalue()
        assert TOKEN not in caplog.text
        assert snapshot(project) == before

    def test_a_token_under_a_credential_key_is_refused_and_never_echoed(
        self,
        replay: SetupReplay,
        project: Path,
        valid_text: str,
        write_config: Callable[..., Path],
        output: io.StringIO,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        write_config(valid_text.replace("  host: github\n", f"  host: github\n  token: {TOKEN}\n"))
        before = snapshot(project)
        caplog.set_level(logging.DEBUG)
        with pytest.raises(SEHarnessConfigCredential) as raised:
            asyncio.run(replay.replay())
        assert "git.token" in str(raised.value)
        assert TOKEN not in str(raised.value)
        assert TOKEN not in output.getvalue()
        assert TOKEN not in caplog.text
        assert snapshot(project) == before

    def test_a_folder_holding_a_project_is_refused(
        self, replay: SetupReplay, project: Path, write_config: Callable[..., Path]
    ) -> None:
        write_config()
        (project / "pyproject.toml").write_text("[project]\nname = 'x'\n", encoding="utf-8")
        before = snapshot(project)
        with pytest.raises(SESetupFolderHoldsProjectError) as raised:
            asyncio.run(replay.replay())
        assert str(project) in str(raised.value)
        assert raised.value.exit_code == ExitCode.FAILURE
        assert snapshot(project) == before
