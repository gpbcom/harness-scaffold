from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Tuple

import pytest
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport
from tests.module.spec.mockup.helpers import MockupProject

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
GUARDED = "hscaffold"
OPTIONS = ["--screen", "--changed", "--base", "--format", "--folder"]
FIELDS = {"screen", "state", "device", "theme", "check", "message"}


class TestSpecGuiCheckCommand:
    def _enter(self, root: Path, home: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(root)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))

    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, gui: bool = True) -> MockupProject:
        project = MockupProject(tmp_path, gui=gui)
        self._enter(project.root, project.home, monkeypatch)
        return project

    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {str(path): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}

    def _run(
        self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, *arguments: str
    ) -> Tuple[int, str, str]:
        for key, value in ENVIRONMENT.items():
            monkeypatch.setenv(key, value)
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(["spec", "gui", "check", *arguments], prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, GUARDED))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out, captured.err

    def test_the_gui_group_help_lists_check(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "gui", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        assert "check" in result.output.split()

    def test_the_command_help_lists_every_option(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "gui", "check", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0, result.output
        text = " ".join(result.output.split())
        for option in OPTIONS:
            assert option in text

    def test_a_folder_with_no_harness_yaml_exits_two_and_says_so(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root = tmp_path / "project"
        root.mkdir()
        self._enter(root, tmp_path, monkeypatch)
        code, out, err = self._run(capsys, monkeypatch)
        assert code == 2
        assert "harness.yaml" in out + err

    def test_an_invalid_gui_key_exits_two_and_says_so(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch, gui=False)
        config = project.root / "harness.yaml"
        config.write_text(config.read_text(encoding="utf-8") + "gui:\n  interfaces: nonsense\n", encoding="utf-8")
        code, out, err = self._run(capsys, monkeypatch)
        assert code == 2
        assert "gui.interfaces" in out + err

    def test_changed_without_a_base_exits_two(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, out, err = self._run(capsys, monkeypatch, "--changed")
        assert code == 2
        assert "--base" in out + err

    def test_a_project_with_no_graphical_interface_says_the_check_is_off_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch, gui=False)
        before = self._snapshot(project.root)
        code, out, err = self._run(capsys, monkeypatch)
        assert code == 0, err
        assert "No graphical interface declared" in out
        assert self._snapshot(project.root) == before

    def test_a_project_with_a_missing_mock_up_exits_one_and_names_the_gap(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, out, err = self._run(capsys, monkeypatch)
        assert code == 1, err
        assert "FAIL" in out
        assert "s-f6-01" in out.lower()
        assert "missing" in out.lower()

    def test_the_json_format_prints_the_findings_and_exits_one(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, out, err = self._run(capsys, monkeypatch, "--format", "json")
        assert code == 1, err
        findings = json.loads(out)["findings"]
        assert findings
        for finding in findings:
            assert set(finding) >= FIELDS
