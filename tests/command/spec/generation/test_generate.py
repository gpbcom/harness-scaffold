from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

import pytest
import yaml
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.spec.generation.generate import SpecGenerateCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
GUARDED = "hscaffold"


class TestSpecGenerateCommand:
    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        project = tmp_path / "project"
        project.mkdir()
        home = tmp_path / "home"
        home.mkdir()
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        data = {
            "project": {"name": "demo-project", "description": "A project for the spec generate tests"},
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
            app(["spec", "generate", *arguments], prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, GUARDED))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out, captured.err

    def test_the_command_help_lists_the_from_and_folder_options(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "generate", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        text = " ".join(result.output.split())
        assert "--from" in text
        assert "--folder" in text

    def test_the_spec_group_help_lists_generate(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        assert "generate" in result.output
        assert SpecGenerateCommand.HELP.split(".")[0] in " ".join(result.output.split())

    def test_the_names_and_helps_are_the_pinned_ones(self) -> None:
        assert SpecGenerateCommand.NAME == "generate"
        assert SpecGenerateCommand.HELP == "Generate the specifications from the confirmed interview record."
        assert SpecGenerateCommand.FROM_HELP == "The interview record, docs/INTERVIEW.md when omitted."
        assert SpecGenerateCommand.FOLDER_HELP == "Folder of the specifications, docs/specs when omitted."

    def test_the_callback_is_the_generate_method(self) -> None:
        command = SpecGenerateCommand()
        assert command.callback() == command.generate

    def test_a_draft_record_is_a_usage_error_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        record = project / "docs" / "INTERVIEW.md"
        record.parent.mkdir()
        record.write_text("# Interview record\n\n**Status:** draft\n", encoding="utf-8")
        before = self._snapshot(project)
        code, _, err = self._run(capsys, monkeypatch)
        assert code == int(ExitCode.USAGE), err
        assert int(ExitCode.USAGE) == 2
        assert self._snapshot(project) == before
        assert not list(project.rglob(".generation.json"))
        assert not (project / "docs" / "specs").exists()

    def test_a_missing_record_is_a_usage_error(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        before = self._snapshot(project)
        code, _, err = self._run(capsys, monkeypatch, "--from", "docs/MISSING.md")
        assert code == int(ExitCode.USAGE), err
        assert self._snapshot(project) == before
