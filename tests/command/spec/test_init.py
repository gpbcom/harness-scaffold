from __future__ import annotations

from pathlib import Path
from typing import List, Optional, Tuple

import pytest
import yaml

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
GUARDED = "hscaffold"


class TestSpecInitCommand:
    def _write_harness(self, folder: Path, specs: bool = True) -> None:
        data = {
            "project": {"name": "demo-project", "description": "A project for the spec init tests"},
            "languages": ["python"],
            "git": {"host": "github", "main-branch": "main", "development-branch": "develop"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
            "modules": {"tickets": True, "specs": specs, "board": True, "rules": True, "qa": True},
        }
        (folder / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

    def _snapshot(self, folder: Path) -> List[Tuple[str, bytes, int]]:
        entries = []
        for path in sorted(folder.rglob("*")):
            data = b"" if path.is_dir() else path.read_bytes()
            entries.append((str(path.relative_to(folder)), data, path.stat().st_mtime_ns))
        return entries

    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, specs: Optional[bool] = True) -> Path:
        project = tmp_path / "project"
        project.mkdir()
        home = tmp_path / "home"
        home.mkdir()
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        if specs is not None:
            self._write_harness(project, specs)
        return project

    def _run(
        self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, *arguments: str
    ) -> Tuple[int, str]:
        for key, value in ENVIRONMENT.items():
            monkeypatch.setenv(key, value)
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(["spec", "init", *arguments], prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, GUARDED))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out + captured.err

    def test_init_with_yes_writes_the_root_readme_and_asks_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        code, output = self._run(capsys, monkeypatch, "--yes")
        assert code == 0, output
        assert (project / "docs" / "specs" / "README.md").is_file()
        assert "[y/N]" not in output

    def test_a_second_run_exits_zero_and_changes_no_file(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        assert self._run(capsys, monkeypatch, "--yes")[0] == 0
        before = self._snapshot(project)
        second_code, second_output = self._run(capsys, monkeypatch, "--yes")
        assert second_code == 0, second_output
        assert self._snapshot(project) == before

    def test_the_folder_option_writes_the_readme_in_that_folder(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        code, output = self._run(capsys, monkeypatch, "--folder", "specs", "--yes")
        assert code == 0, output
        assert (project / "specs" / "README.md").is_file()
        assert not (project / "docs" / "specs").exists()

    def test_without_harness_yaml_the_exit_code_is_two_and_nothing_is_written(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch, specs=None)
        code, output = self._run(capsys, monkeypatch, "--yes")
        assert code == 2
        assert "harness.yaml" in output
        assert self._snapshot(project) == []

    def test_with_the_specs_module_off_the_exit_code_is_one_and_the_output_names_the_key(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch, specs=False)
        code, output = self._run(capsys, monkeypatch, "--yes")
        assert code == 1
        assert "modules.specs" in output
        assert not (project / "docs").exists()

    def test_a_folder_outside_the_project_exits_two(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        code, _output = self._run(capsys, monkeypatch, "--folder", "../x", "--yes")
        assert code == 2
        assert not (tmp_path / "x").exists()
        assert not (project / "docs").exists()
