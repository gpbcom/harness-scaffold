from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import pytest
import yaml
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.module.spec.mockup.exception import SESpecMockupBrowserMissing
from hscaffold.module.spec.mockup.mockup import SpecMockups

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
GUARDED = "hscaffold"
OPTIONS = ["--screen", "--state", "--persona", "--interface", "--force", "--format", "--folder"]


class TestSpecMockupsCommand:
    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        project = tmp_path / "project"
        project.mkdir()
        home = tmp_path / "home"
        home.mkdir()
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        data = {
            "project": {"name": "demo-project", "description": "A project for the spec mockups tests"},
            "languages": ["python"],
            "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"tickets": True, "specs": True, "board": True, "rules": True, "qa": True},
        }
        (project / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")
        return project

    def _snapshot(self, project: Path) -> Dict[str, bytes]:
        return {str(path): path.read_bytes() for path in sorted(project.rglob("*")) if path.is_file()}

    def _run(
        self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, *arguments: str
    ) -> Tuple[int, str, str]:
        for key, value in ENVIRONMENT.items():
            monkeypatch.setenv(key, value)
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(["spec", "gui", "mockups", *arguments], prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, GUARDED))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out, captured.err

    def test_the_gui_group_help_lists_mockups(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "gui", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        assert "mockups" in " ".join(result.output.split())

    def test_the_command_help_lists_every_option(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "gui", "mockups", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        text = " ".join(result.output.split())
        for option in OPTIONS:
            assert option in text

    def test_a_project_with_no_graphical_interface_says_mock_ups_are_off_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        before = self._snapshot(project)
        code, out, err = self._run(capsys, monkeypatch)
        assert code == 0, err
        assert SpecMockups.OFF_MESSAGE == "Mock-ups: off, no graphical interface is declared in harness.yaml."
        assert out.strip() == SpecMockups.OFF_MESSAGE
        assert self._snapshot(project) == before

    def test_a_missing_browser_is_a_usage_error_with_exit_code_two(self) -> None:
        assert SESpecMockupBrowserMissing.EXIT_CODE == ExitCode.USAGE
        assert int(SESpecMockupBrowserMissing.EXIT_CODE) == 2
