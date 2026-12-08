from __future__ import annotations

import os
import shutil
import subprocess
import sysconfig
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.commands.interviews.interview import InterviewCommand


class TestInterviewCommand:
    ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb"}

    def _run(self, arguments: List[str], folder: Path) -> Tuple[int, str]:
        script = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
        assert script is not None
        home = folder.parent / "home"
        home.mkdir(exist_ok=True)
        result = subprocess.run(
            [script, *arguments],
            cwd=folder,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            timeout=60,
            env={**os.environ, **self.ENVIRONMENT, "HOME": str(home)},
            check=False,
        )
        return result.returncode, (result.stdout + result.stderr).decode("utf-8", errors="replace")

    def test_the_command_is_named_interview(self) -> None:
        assert InterviewCommand.NAME == "interview"

    def test_without_a_terminal_it_exits_2_and_writes_nothing(self, tmp_path: Path) -> None:
        folder = tmp_path / "project"
        folder.mkdir()
        code, output = self._run(["interview"], folder)
        assert code == 2
        assert "needs a person" in " ".join(output.split())
        assert not (folder / "docs" / "INTERVIEW.md").exists()
        assert not (folder / ".claude").exists()
        assert list(folder.iterdir()) == []

    def test_the_main_help_lists_the_command(self, tmp_path: Path) -> None:
        code, output = self._run(["--help"], tmp_path)
        assert code == 0
        assert "interview" in output

    @pytest.mark.parametrize("expected", ["--tool", "Usage:"])
    def test_the_command_help_lists_its_option(self, tmp_path: Path, expected: str) -> None:
        code, output = self._run(["interview", "--help"], tmp_path)
        assert code == 0
        assert expected in output
