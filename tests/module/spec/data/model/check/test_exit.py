from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.spec.check.enums import SpecReportFormat
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.data.model.check.check import DataModelCheck
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.data.model.check.helpers import DataModelProject


class TestDataModelExit:
    def _run(
        self,
        project: DataModelProject,
        checks: List[DataModelCheck],
        report_format: SpecReportFormat = SpecReportFormat.TEXT,
    ) -> Tuple[ExitCode, str]:
        probe = TtyProbe(interactive=False)
        flow = SpecCheck(
            project.roots(),
            console=TerminalConsole(probe=probe),
            report_format=report_format,
            checks=checks,
        )
        code = flow.check()
        return code, probe.output.getvalue()

    def _data_model(self, project: DataModelProject) -> DataModelCheck:
        model = project.code_model("HarnessConfiguration", 3, ["name", "port", "extra"])
        return DataModelCheck(project.root, packs=[project.pack(model)])

    @pytest.mark.parametrize("broken", [False, True])
    def test_the_exit_code_is_the_one_without_the_check(self, tmp_path: Path, broken: bool) -> None:
        project = DataModelProject(tmp_path)
        if broken:
            project.replace(project.RULE_TWO, "Filled in.", "See [it](missing.md).")
        baseline, _ = self._run(project, [])

        code, _ = self._run(project, [self._data_model(project)])

        assert baseline == (ExitCode.FAILURE if broken else ExitCode.SUCCESS)
        assert code == baseline

    def test_with_no_terminal_the_questions_are_printed_as_warnings_and_nothing_is_asked(self, tmp_path: Path) -> None:
        project = DataModelProject(tmp_path)

        code, output = self._run(project, [self._data_model(project)])

        assert code == ExitCode.SUCCESS
        assert "Question" not in output
        assert "FAIL" not in output
        warnings = [line for line in output.splitlines() if line.startswith("WARN  data-model  ")]
        assert len(warnings) == 2
        assert any(line.startswith(f"WARN  data-model  {project.ENTITY_TWO}:") for line in warnings)
        assert any(
            line.startswith(f"WARN  data-model  {project.ENTITY_ONE}:{project.fields_line(project.ENTITY_ONE)}")
            and "the field extra" in line
            for line in warnings
        )

    def test_no_file_of_the_project_changes(self, tmp_path: Path) -> None:
        project = DataModelProject(tmp_path)
        before = project.snapshot()

        self._run(project, [self._data_model(project)])

        assert project.snapshot() == before

    @pytest.mark.parametrize("report_format", [SpecReportFormat.TEXT, SpecReportFormat.JSON])
    def test_a_project_with_no_entity_page_gives_the_same_report_as_without_the_check(
        self, tmp_path: Path, report_format: SpecReportFormat
    ) -> None:
        project = DataModelProject(tmp_path, entities=False)
        pack = project.pack(project.code_model("HarnessConfiguration", 3, ["name", "extra"]))

        without = self._run(project, [], report_format)
        with_check = self._run(project, [DataModelCheck(project.root, packs=[pack])], report_format)

        assert with_check == without
        assert pack.calls == []
