from __future__ import annotations

import os
from pathlib import Path

import pytest
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}


class TestRootMark:
    @pytest.fixture(autouse=True)
    def isolated(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        """Run outside any project and home, with no mark, restoring the marks whatever the command writes."""
        monkeypatch.chdir(tmp_path)
        monkeypatch.setenv("HOME", str(tmp_path))
        monkeypatch.setenv("USERPROFILE", str(tmp_path))
        monkeypatch.setenv("APPDATA", str(tmp_path / "AppData" / "Roaming"))
        for name in ("HSCAFFOLD_AGENT", "HSCAFFOLD_SCHEDULED"):
            monkeypatch.setenv(name, "")
            monkeypatch.delenv(name)

    def _run(self) -> Result:
        """Run a sub-command that needs neither a project nor the network, after the root callback."""
        return CliRunner().invoke(
            HscaffoldCommand().application(), ["doctor", "--help"], prog_name="hscaffold", env=ENVIRONMENT
        )

    def test_a_scheduled_invocation_takes_the_agent_mark(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("HSCAFFOLD_SCHEDULED", "1")
        result = self._run()
        assert result.exit_code == 0
        assert os.environ["HSCAFFOLD_AGENT"] == "scheduled"

    def test_an_invocation_without_the_mark_takes_no_agent_mark(self) -> None:
        result = self._run()
        assert result.exit_code == 0
        assert "HSCAFFOLD_AGENT" not in os.environ
