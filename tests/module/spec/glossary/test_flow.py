from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Dict, List, Tuple

from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.spec.check.enums import SpecReportFormat
from hscaffold.model.module.spec.clarification.enums import ClarificationAnswer
from hscaffold.model.module.spec.clarification.question.question import ClarificationQuestion
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.clarification.record.record import ClarificationRecord
from hscaffold.module.spec.glossary.check.check import GlossaryCheck
from hscaffold.module.spec.glossary.drift.drift import DriftCheck
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class TestGlossaryFlow:
    PAGE = CheckProject.DECISION
    MISSING = "06-decisions/d9-glossary.md"
    TABLE = (
        "| Term | Definition | Also called |\n"
        "|---|---|---|\n"
        "| hand-off | The patch a worker returns. | handover |\n"
        "| worktree | A git working copy. | |\n"
    )

    def _glossary(self, project: CheckProject, body: str) -> None:
        project.replace(self.PAGE, "Filled in.", f"Filled in.\n\n{body}")

    def _project(self, tmp_path: Path, body: str = TABLE) -> CheckProject:
        project = CheckProject(tmp_path)
        self._glossary(project, body)
        return project

    def _run(
        self,
        project: CheckProject,
        report_format: SpecReportFormat = SpecReportFormat.TEXT,
        checks: bool = True,
        page: str = PAGE,
    ) -> Tuple[ExitCode, str]:
        probe = TtyProbe(interactive=False)
        semantic = [GlossaryCheck(page), DriftCheck(page)] if checks else []
        flow = SpecCheck(
            project.roots(),
            console=TerminalConsole(probe=probe),
            report_format=report_format,
            checks=semantic,
        )
        code = flow.check()
        return code, probe.output.getvalue()

    def _json(self, project: CheckProject, page: str = PAGE) -> Tuple[ExitCode, Dict[str, List[Dict[str, JsonValue]]]]:
        code, raw = self._run(project, SpecReportFormat.JSON, page=page)
        return code, json.loads(raw)

    def _drift(self, project: CheckProject) -> None:
        project.replace(project.RULE_ONE, "Filled in.", "The handoff comes first.")

    def test_a_clean_glossary_gives_success_and_no_question(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        code, data = self._json(project)
        assert code == ExitCode.SUCCESS
        assert data["findings"] == []
        assert data["questions"] == []

    def test_no_glossary_page_gives_exactly_one_question_of_the_glossary_check(self, tmp_path: Path) -> None:
        project = CheckProject(tmp_path)
        code, data = self._json(project, self.MISSING)
        assert code == ExitCode.SUCCESS
        assert [item["check"] for item in data["questions"]] == ["glossary"]
        assert data["questions"][0]["page"] == self.MISSING

    def test_an_unreadable_glossary_fails_as_the_breach_alone_and_is_said_once(self, tmp_path: Path) -> None:
        project = self._project(tmp_path, body="There is no table here.\n")
        project.replace(project.RULE_TWO, "Filled in.", "See [it](missing.md).")
        alone, _ = self._run(project, checks=False)
        code, output = self._run(project)
        notice = GlossaryCheck.UNREADABLE.format(page=self.PAGE)
        lines = output.splitlines()
        assert alone == ExitCode.FAILURE
        assert code == alone
        assert any(line.startswith("FAIL  ") for line in lines)
        assert sum(1 for line in lines if notice in line) == 1

    def test_with_no_terminal_each_question_is_a_warning_line_and_the_code_is_success(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._drift(project)
        code, output = self._run(project)
        lines = output.splitlines()
        assert code == ExitCode.SUCCESS
        warnings = [line for line in lines if line.startswith("WARN  drift  ")]
        assert len(warnings) == 1
        assert "'handoff' is another spelling of the glossary term 'hand-off'." in warnings[0]

    def test_terminology_findings_alone_leave_the_code_and_every_file_unchanged(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._drift(project)
        before = project.snapshot()
        code, _ = self._run(project)
        assert code == ExitCode.SUCCESS
        assert project.snapshot() == before

    def test_a_kept_question_is_not_raised_again_on_the_same_text(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._drift(project)
        _, first = self._json(project)
        assert len(first["questions"]) == 1
        question = ClarificationQuestion.model_validate(first["questions"][0])
        kept = question.answered(ClarificationAnswer.KEEP, datetime.now(UTC))
        ClarificationRecord(project.root).write([kept])
        _, second = self._json(project)
        assert second["questions"] == []

    def test_the_json_lists_the_questions_apart_from_the_findings(self, tmp_path: Path) -> None:
        project = self._project(tmp_path)
        self._drift(project)
        project.replace(project.RULE_TWO, "Filled in.", "See [it](missing.md).")
        code, data = self._json(project)
        assert code == ExitCode.FAILURE
        assert sorted(data) == ["findings", "questions"]
        assert len(data["findings"]) >= 1
        assert {item["check"] for item in data["findings"]}.isdisjoint({"glossary", "drift"})
        assert [item["check"] for item in data["questions"]] == ["drift"]
