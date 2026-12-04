from __future__ import annotations

import importlib.metadata
import os
import shutil
import subprocess
import sysconfig
from pathlib import Path
from typing import Dict, List

import pytest


class TestConsoleScript:
    EXPECTED_VALUE = "hscaffold.commands.hscaffold_command:HscaffoldCommand.main"

    @pytest.fixture
    def script(self) -> str:
        found = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
        assert found is not None
        return found

    def _environment(self) -> Dict[str, str]:
        return {**os.environ, "NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb"}

    def _run(self, script: str, arguments: List[str], folder: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            [script, *arguments], cwd=folder, capture_output=True, timeout=60, env=self._environment()
        )

    def _text(self, data: bytes) -> str:
        return data.decode("utf-8", errors="replace").replace("\r\n", "\n")

    def _entry_points(self, group: str) -> List[importlib.metadata.EntryPoint]:
        distribution = importlib.metadata.distribution("harness-scaffold")
        return [entry for entry in distribution.entry_points if entry.group == group]

    def test_the_distribution_declares_exactly_one_console_script(self) -> None:
        entries = self._entry_points("console_scripts")
        assert [(entry.name, entry.value) for entry in entries] == [("hscaffold", self.EXPECTED_VALUE)]

    def test_the_distribution_declares_no_gui_script(self) -> None:
        assert self._entry_points("gui_scripts") == []

    def test_the_script_is_installed(self) -> None:
        assert shutil.which("hscaffold", path=sysconfig.get_path("scripts")) is not None

    def test_version_prints_the_name_and_the_version_only(self, script: str, tmp_path: Path) -> None:
        result = self._run(script, ["--version"], tmp_path)
        expected = f"hscaffold {importlib.metadata.version('harness-scaffold')}\n"
        assert result.returncode == 0
        assert self._text(result.stdout) == expected
        assert result.stderr == b""

    def test_version_twice_gives_the_same_result_and_touches_no_file(self, script: str, tmp_path: Path) -> None:
        first = self._run(script, ["--version"], tmp_path)
        second = self._run(script, ["--version"], tmp_path)
        assert (first.returncode, first.stdout, first.stderr) == (second.returncode, second.stdout, second.stderr)
        assert list(tmp_path.iterdir()) == []

    @pytest.mark.parametrize("expected", ["Usage:", "--version", "--help"])
    def test_help_lists_the_usage_and_the_options(self, script: str, tmp_path: Path, expected: str) -> None:
        result = self._run(script, ["--help"], tmp_path)
        assert result.returncode == 0
        assert expected in self._text(result.stdout)
