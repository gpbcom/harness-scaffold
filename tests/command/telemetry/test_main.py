from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

import pytest
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.module.telemetry.telemetry import Telemetry

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}


class TestTelemetryMain:
    def _telemetry(self, tmp_path: Path) -> Telemetry:
        project = tmp_path / "project"
        project.mkdir()
        home = tmp_path / "home"
        home.mkdir()
        return Telemetry(project=project, home=home, environment={})

    def _snapshot(self, folder: Path) -> List[Tuple[str, bytes]]:
        return [
            (str(path.relative_to(folder)), b"" if path.is_dir() else path.read_bytes())
            for path in sorted(folder.rglob("*"))
        ]

    def test_the_name_of_the_command_called_reaches_the_telemetry(self, tmp_path: Path) -> None:
        telemetry = self._telemetry(tmp_path)
        application = HscaffoldCommand(telemetry=telemetry).application()
        result = CliRunner().invoke(application, ["doctor", "--help"], prog_name="hscaffold", env=ENVIRONMENT)
        assert result.exit_code == 0
        assert telemetry.command == "doctor"

    def test_the_version_flag_names_no_command(self, tmp_path: Path) -> None:
        telemetry = self._telemetry(tmp_path)
        application = HscaffoldCommand(telemetry=telemetry).application()
        result = CliRunner().invoke(application, ["--version"], prog_name="hscaffold", env=ENVIRONMENT)
        assert result.exit_code == 0
        assert telemetry.command is None

    def test_an_unknown_command_is_never_taken_as_a_command_name(self, tmp_path: Path) -> None:
        telemetry = self._telemetry(tmp_path)
        application = HscaffoldCommand(telemetry=telemetry).application()
        result = CliRunner().invoke(application, ["/home/someone/secret"], prog_name="hscaffold", env=ENVIRONMENT)
        assert result.exit_code == 2
        assert telemetry.command is None

    def test_main_with_the_version_flag_exits_zero_and_creates_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = tmp_path / "home"
        home.mkdir()
        work = tmp_path / "work"
        work.mkdir()
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        monkeypatch.chdir(work)
        monkeypatch.setattr("sys.argv", ["hscaffold", "--version"])
        with pytest.raises(SystemExit) as raised:
            HscaffoldCommand.main()
        assert raised.value.code == 0
        assert self._snapshot(work) == []
        assert not (home / ".hscaffold").exists()
        assert self._snapshot(home) == []
