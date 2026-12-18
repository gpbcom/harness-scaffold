from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
import typer
import yaml
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.telemetry.telemetry import TelemetryCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.telemetry.queue.queue import TelemetryQueue
from hscaffold.module.telemetry.telemetry import Telemetry
from tests.module.lifecycle.tty import TtyProbe

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}


class TestTelemetryCommand:
    def _project(self, tmp_path: Path) -> Tuple[Path, Path]:
        project = tmp_path / "project"
        project.mkdir()
        home = tmp_path / "home"
        home.mkdir()
        data = {
            "project": {"name": "demo-project", "description": "A project for the telemetry command tests"},
            "languages": ["python"],
            "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"tickets": True, "specs": True, "board": True, "rules": True, "qa": True},
        }
        (project / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
        return project, home

    def _telemetry(self, project: Path, home: Path, answers: str, interactive: bool = True) -> Telemetry:
        console = TerminalConsole(probe=TtyProbe(answers, interactive=interactive))
        return Telemetry(project=project, home=home, environment={}, console=console)

    def _application(self, telemetry: Telemetry) -> typer.Typer:
        return HscaffoldCommand(telemetry=telemetry).application()

    def _snapshot(self, folder: Path) -> List[Tuple[str, bytes]]:
        return [
            (str(path.relative_to(folder)), b"" if path.is_dir() else path.read_bytes())
            for path in sorted(folder.rglob("*"))
        ]

    def _key(self, project: Path) -> Optional[bool]:
        data = yaml.safe_load((project / "harness.yaml").read_text(encoding="utf-8"))
        return data.get("telemetry")

    def _group(self) -> typer.models.TyperInfo:
        app = HscaffoldCommand().application()
        groups = [group for group in app.registered_groups if group.name == TelemetryCommand.NAME]
        assert len(groups) == 1
        return groups[0]

    def test_the_application_has_a_telemetry_group_with_its_help(self) -> None:
        group = self._group()
        assert group.typer_instance is not None
        assert group.help == TelemetryCommand.HELP
        assert group.typer_instance.info.help == TelemetryCommand.HELP

    def test_the_telemetry_group_has_exactly_the_commands_on_and_off_with_their_help(self) -> None:
        group = self._group()
        assert group.typer_instance is not None
        commands = group.typer_instance.registered_commands
        assert [command.name for command in commands] == ["on", "off"]
        assert commands[0].help == TelemetryCommand.ON_HELP
        assert commands[1].help == TelemetryCommand.OFF_HELP
        assert TelemetryCommand.ON_HELP
        assert TelemetryCommand.OFF_HELP

    def test_on_then_yes_turns_telemetry_on_and_off_turns_it_off(self, tmp_path: Path) -> None:
        project, home = self._project(tmp_path)
        telemetry = self._telemetry(project, home, "yes\n")
        runner = CliRunner()
        result = runner.invoke(
            self._application(telemetry), ["telemetry", "on"], prog_name="hscaffold", env=ENVIRONMENT
        )
        assert result.exit_code == 0, result.output
        assert self._key(project) is True
        granted = TelemetryQueue(project, home).read().consent
        assert granted is not None
        result = runner.invoke(
            self._application(self._telemetry(project, home, "")),
            ["telemetry", "off"],
            prog_name="hscaffold",
            env=ENVIRONMENT,
        )
        assert result.exit_code == 0, result.output
        assert self._key(project) is not True
        assert TelemetryQueue(project, home).read().consent != granted

    def test_on_without_a_terminal_exits_two_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project, home = self._project(tmp_path)
        before: Dict[str, List[Tuple[str, bytes]]] = {
            "project": self._snapshot(project),
            "home": self._snapshot(home),
        }
        telemetry = self._telemetry(project, home, "yes\n", interactive=False)
        monkeypatch.setattr("sys.argv", ["hscaffold", "telemetry", "on"])
        code = ErrorReport().guard(self._application(telemetry), "hscaffold")
        assert code == ExitCode.USAGE
        assert int(code) == 2
        assert self._snapshot(project) == before["project"]
        assert self._snapshot(home) == before["home"]
