from __future__ import annotations

import sys
from pathlib import Path

import pytest

from hscaffold.modules.setup.exceptions import SESetupNoTerminalError
from hscaffold.modules.setup.launches.launch import SetupLaunch
from hscaffold.modules.setup.replays.exceptions import (
    SESetupReplayConfigElsewhereError,
    SESetupReplayUnknownNameError,
)
from tests.setup.helpers import tree
from tests.setup.launches.stdin_watch import StdinWatch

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


def write_cobol_config(folder: Path) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "harness.yaml"
    path.write_text(COBOL_CONFIG, encoding="utf-8")
    return path


class TestSetupLaunch:
    def test_no_config_starts_the_wizard_which_refuses_without_a_terminal(self, tmp_path: Path) -> None:
        before = tree(tmp_path)

        with pytest.raises(SESetupNoTerminalError):
            SetupLaunch(tmp_path, None, "0.1.0").launch()

        assert tree(tmp_path) == before

    def test_a_config_in_another_folder_is_refused(self, tmp_path: Path) -> None:
        folder = tmp_path / "project"
        folder.mkdir()
        config = write_cobol_config(tmp_path / "elsewhere")
        folder_before = tree(folder)
        elsewhere_before = tree(config.parent)

        with pytest.raises(SESetupReplayConfigElsewhereError):
            SetupLaunch(folder, config, "0.1.0").launch()

        assert tree(folder) == folder_before
        assert tree(config.parent) == elsewhere_before

    def test_a_replay_with_an_unknown_language_names_it_and_asks_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        config = write_cobol_config(tmp_path)
        watch = StdinWatch()
        monkeypatch.setattr(sys, "stdin", watch)

        with pytest.raises(SESetupReplayUnknownNameError) as raised:
            SetupLaunch(tmp_path, config, "0.1.0").launch()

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
            SetupLaunch(None, Path("harness.yaml"), "0.1.0").launch()

    def test_the_folder_is_the_working_folder_when_none_is_given(self) -> None:
        assert SetupLaunch(None, None, "").folder == Path.cwd()
