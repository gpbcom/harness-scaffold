from __future__ import annotations

from pathlib import Path
from typing import Callable, Tuple

import pytest
from typer.testing import Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.error.report import ErrorReport


class TestTicketPlanWorkflow:
    def _plan_path(self, project: Path) -> Path:
        return project / "docs" / "tickets" / "T1.01" / "PLAN.md"

    def _guarded(self, capsys: pytest.CaptureFixture[str], *arguments: str) -> Tuple[int, str]:
        app = HscaffoldCommand().application()

        def application(prog_name: str) -> None:
            app(list(arguments), prog_name=prog_name)

        try:
            code = int(ErrorReport().guard(application, HscaffoldCommand.NAME))
        except SystemExit as error:
            code = int(error.code) if isinstance(error.code, int) else int(ExitCode.SUCCESS)
        captured = capsys.readouterr()
        return code, captured.out + captured.err

    def test_plan_with_the_quick_pack_records_it_in_the_plan(
        self, project: Path, invoke: Callable[..., Result]
    ) -> None:
        result = invoke(["ticket", "plan", "T1.01", "--workflow", "quick"])
        assert result.exit_code == 0, result.output
        lines = self._plan_path(project).read_text(encoding="utf-8").splitlines()
        assert "**Workflow:** `quick` version 1" in lines

    def test_an_unknown_pack_is_named_and_no_plan_is_written(
        self, project: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        code, output = self._guarded(capsys, "ticket", "plan", "T1.01", "--workflow", "nosuchpack")
        assert code == int(ExitCode.FAILURE), output
        assert "nosuchpack" in output
        assert not self._plan_path(project).exists()

    def test_the_plan_help_lists_the_workflow_option(self, invoke: Callable[..., Result]) -> None:
        result = invoke(["ticket", "plan", "--help"])
        assert result.exit_code == 0
        assert "--workflow" in result.output

    def test_plan_of_a_ticket_with_no_size_and_no_option_records_no_pack(
        self, project: Path, invoke: Callable[..., Result]
    ) -> None:
        result = invoke(["ticket", "plan", "T1.01"])
        assert result.exit_code == 0, result.output
        assert "**Workflow:**" not in self._plan_path(project).read_text(encoding="utf-8")
