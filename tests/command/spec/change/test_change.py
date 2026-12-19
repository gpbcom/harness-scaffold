from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import pytest
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport
from tests.module.spec.check.helpers import CheckProject

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
GUARDED = "hscaffold"
TICKET = "T2.13"
SUB_COMMANDS = ["new", "check", "merge", "archive"]
DELTA = "specs:\n  change-format: delta\n"


class TestChange:
    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, delta: bool = False) -> CheckProject:
        project = CheckProject(tmp_path)
        if delta:
            config = project.root / "harness.yaml"
            config.write_text(config.read_text(encoding="utf-8") + DELTA, encoding="utf-8")
        monkeypatch.chdir(project.root)
        monkeypatch.setenv("HOME", str(project.home))
        monkeypatch.setenv("USERPROFILE", str(project.home))
        return project

    def _snapshot(self, root: Path) -> Dict[str, bytes]:
        return {str(path.relative_to(root)): path.read_bytes() for path in sorted(root.rglob("*")) if path.is_file()}

    def _run(
        self, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, *arguments: str
    ) -> Tuple[int, str]:
        for key, value in ENVIRONMENT.items():
            monkeypatch.setenv(key, value)
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(["spec", "change", *arguments], prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, GUARDED))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out + captured.err

    def _help(self, *arguments: str) -> str:
        result = CliRunner().invoke(HscaffoldCommand().application(), list(arguments), env=ENVIRONMENT)
        assert result.exit_code == 0, result.output
        return " ".join(result.output.split())

    def test_the_change_help_lists_its_four_sub_commands(self) -> None:
        output = self._help("spec", "change", "--help")
        for name in SUB_COMMANDS:
            assert name in output

    def test_the_merge_help_shows_its_options(self) -> None:
        output = self._help("spec", "change", "merge", "--help")
        for option in ("--yes", "--dry-run", "--folder"):
            assert option in output

    @pytest.mark.parametrize("name", SUB_COMMANDS)
    def test_a_sub_command_without_a_ticket_exits_two(
        self, name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        code, output = self._run(capsys, monkeypatch, name)
        assert code == 2, output

    @pytest.mark.parametrize("name", SUB_COMMANDS)
    def test_without_a_specs_section_a_sub_command_exits_one_and_names_the_key(
        self, name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        before = self._snapshot(project.root)
        code, output = self._run(capsys, monkeypatch, name, TICKET)
        assert code == 1, output
        assert "specs.change-format" in output
        assert self._snapshot(project.root) == before

    @pytest.mark.parametrize("arguments", [["check", TICKET], ["merge", TICKET, "--yes"], ["archive", TICKET]])
    def test_with_the_delta_format_and_no_proposal_a_sub_command_exits_two_and_writes_nothing(
        self,
        arguments: List[str],
        tmp_path: Path,
        monkeypatch: pytest.MonkeyPatch,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        project = self._project(tmp_path, monkeypatch, delta=True)
        before = self._snapshot(project.root)
        code, output = self._run(capsys, monkeypatch, *arguments)
        assert code == 2, output
        assert self._snapshot(project.root) == before

    @pytest.mark.parametrize("name", SUB_COMMANDS)
    def test_a_malformed_ticket_exits_two(
        self, name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch, delta=True)
        code, output = self._run(capsys, monkeypatch, name, "not-a-ticket")
        assert code == 2, output

    @pytest.mark.parametrize("name", ["init", "new", "check"])
    def test_the_earlier_spec_commands_are_still_there(self, name: str) -> None:
        assert name in self._help("spec", "--help")

    def test_spec_check_of_the_clean_project_still_exits_zero(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        self._project(tmp_path, monkeypatch)
        for key, value in ENVIRONMENT.items():
            monkeypatch.setenv(key, value)
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(["spec", "check"], prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, GUARDED))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else 0
        assert code == 0, capsys.readouterr().out
