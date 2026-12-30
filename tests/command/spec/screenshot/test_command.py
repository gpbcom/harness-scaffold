from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
import yaml
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport
from hscaffold.extension.adapter.capture.playwright.playwright import BrowserCapture
from hscaffold.model.extension.adapter.capture.exception import SECaptureUnavailableError
from hscaffold.module.spec.screenshot.screenshot import SpecScreenshots

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
GUARDED = "hscaffold"
OPTIONS = ["--screen", "--device", "--theme", "--force", "--format", "--folder"]


class TestSpecScreenshotsCommand:
    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        project = tmp_path / "project"
        project.mkdir()
        home = tmp_path / "home"
        home.mkdir()
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        data = {
            "project": {"name": "demo-project", "description": "A project for the spec screenshots tests"},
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
            app(["spec", "gui", "screenshots", *arguments], prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, GUARDED))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out, captured.err

    def test_the_gui_group_help_lists_screenshots_beside_mockups(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "gui", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        text = " ".join(result.output.split())
        assert "mockups" in text
        assert "screenshots" in text

    def test_the_command_help_lists_every_option(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "gui", "screenshots", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        text = " ".join(result.output.split())
        for option in OPTIONS:
            assert option in text

    def test_a_project_with_no_graphical_interface_says_screenshots_are_off_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        before = self._snapshot(project)
        code, out, err = self._run(capsys, monkeypatch)
        assert code == 0, err
        assert "off" in out.lower()
        assert self._snapshot(project) == before

    def test_the_options_reach_the_screenshots_module(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        seen: List[Tuple[Optional[str], Optional[str], Optional[str], bool, str]] = []

        def record(self: SpecScreenshots) -> ExitCode:
            seen.append((self.screen, self.device, self.theme, self.force, str(self.report_format)))
            return ExitCode.SUCCESS

        monkeypatch.setattr(SpecScreenshots, "screenshots", record)
        code, _, err = self._run(
            capsys,
            monkeypatch,
            *["--screen", "S-F10-01", "--device", "mobile", "--theme", "dark", "--force", "--format", "json"],
        )
        assert code == 0, err
        assert seen == [("S-F10-01", "mobile", "dark", True, "json")]

    def test_a_missing_browser_exits_two_and_names_the_cause_and_the_action(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)

        def refuse(self: SpecScreenshots) -> ExitCode:
            raise SECaptureUnavailableError(BrowserCapture.UNAVAILABLE_CAUSE, BrowserCapture.UNAVAILABLE_ACTION)

        monkeypatch.setattr(SpecScreenshots, "screenshots", refuse)
        code, out, err = self._run(capsys, monkeypatch)
        text = " ".join((out + " " + err).split())
        assert code == 2
        assert " ".join(BrowserCapture.UNAVAILABLE_CAUSE.split()) in text
        assert " ".join(BrowserCapture.UNAVAILABLE_ACTION.split()) in text
        assert "browser" in text.lower()

    def test_a_failed_screenshot_exits_one(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        monkeypatch.setattr(SpecScreenshots, "screenshots", lambda self: ExitCode.FAILURE)
        code, _, _ = self._run(capsys, monkeypatch)
        assert code == 1

    @pytest.mark.parametrize("value", ["xml", "yaml", ""])
    def test_a_format_other_than_text_or_json_is_refused_with_exit_code_two(
        self, value: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        monkeypatch.setattr(SpecScreenshots, "screenshots", lambda self: ExitCode.SUCCESS)
        code, _, _ = self._run(capsys, monkeypatch, "--format", value)
        assert code == 2
