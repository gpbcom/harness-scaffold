from __future__ import annotations

import io
from pathlib import Path
from typing import List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.module.spec.check.check import SpecCheck
from tests.module.spec.check.helpers import CheckProject
from tests.module.spec.check.semantic.stand_in_check import StandInCheck


class TestQuestion:
    def _console(
        self, monkeypatch: pytest.MonkeyPatch, answers: str = "", tty: bool = True
    ) -> Tuple[TerminalConsole, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO(answers)
        monkeypatch.setattr(out, "isatty", lambda: tty)
        monkeypatch.setattr(keys, "isatty", lambda: tty)
        environment = {"COLUMNS": "120", "TERM": "xterm-256color", "NO_COLOR": "1"}
        return TerminalConsole(ModeProbe(environment=environment, stdout=out, stdin=keys)), out

    def _findings(self, project: CheckProject) -> List[ClarificationFinding]:
        return [
            StandInCheck.a_finding(project.RULE_ONE, project.line_of(project.RULE_ONE, "# "), '"quickly" is vague.'),
            StandInCheck.a_finding(project.USE_CASE, project.line_of(project.USE_CASE, "# "), '"fast" is vague.'),
        ]

    def _run(self, project: CheckProject, console: TerminalConsole, findings: List[ClarificationFinding]) -> ExitCode:
        return SpecCheck(project.roots(), console=console, checks=[StandInCheck(findings)]).check()

    def _break_a_link(self, project: CheckProject) -> None:
        project.replace(project.RULE_TWO, "Filled in.", "See [it](missing.md).")

    def test_only_fishy_findings_are_asked_in_a_terminal_and_the_code_is_success(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = CheckProject(tmp_path)
        console, out = self._console(monkeypatch, answers="1\n1\n")

        code = self._run(project, console, self._findings(project))

        text = out.getvalue()
        assert code == ExitCode.SUCCESS
        assert "FAIL" not in text
        assert text.index("Question 1 of 2") < text.index("Question 2 of 2")
        first = text[text.index("Question 1 of 2") : text.index("Question 2 of 2")]
        assert first.index("Within 5 seconds") < first.index("Keep it")

    def test_a_broken_link_alone_gives_the_code_and_the_failures_and_the_questions_come_after(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = CheckProject(tmp_path)
        self._break_a_link(project)
        baseline_code, baseline = project.run()
        console, out = self._console(monkeypatch, answers="s\ns\n")

        code = self._run(project, console, self._findings(project))

        text = out.getvalue()
        assert baseline_code == ExitCode.FAILURE
        assert code == ExitCode.FAILURE
        assert text.startswith(baseline)
        assert text.index("Question 1 of 2") >= len(baseline)

    @pytest.mark.parametrize(("broken", "expected"), [(False, ExitCode.SUCCESS), (True, ExitCode.FAILURE)])
    def test_with_no_terminal_the_warnings_print_nothing_is_asked_and_no_file_changes(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, broken: bool, expected: ExitCode
    ) -> None:
        project = CheckProject(tmp_path)
        if broken:
            self._break_a_link(project)
        findings = self._findings(project)
        before = project.snapshot()
        console, out = self._console(monkeypatch, answers="1\n1\n", tty=False)

        code = self._run(project, console, findings)

        text = out.getvalue()
        assert code == expected
        assert project.snapshot() == before
        assert "Question" not in text
        for finding in findings:
            assert f"WARN  wording  {finding.page}:{finding.line}  {finding.finding}" in text
        assert text.count("Nothing was changed.") >= 1

    def test_a_question_kept_at_the_first_run_is_not_asked_at_the_second_on_the_same_text(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = CheckProject(tmp_path)
        findings = self._findings(project)
        first, first_out = self._console(monkeypatch, answers="k\nk\n")
        second, second_out = self._console(monkeypatch)

        first_code = self._run(project, first, findings)
        second_code = self._run(project, second, findings)

        assert "Question 1 of 2" in first_out.getvalue()
        assert first_code == ExitCode.SUCCESS
        assert second_code == ExitCode.SUCCESS
        assert second_out.getvalue() == ""

    def test_a_crash_of_a_semantic_check_leaves_the_code_and_the_other_checks_alone(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = CheckProject(tmp_path)
        self._break_a_link(project)
        baseline_code, baseline = project.run()
        console, out = self._console(monkeypatch, answers="s\ns\n")
        checks = [StandInCheck(error=RuntimeError("boom")), StandInCheck(self._findings(project))]

        code = SpecCheck(project.roots(), console=console, checks=checks).check()

        text = out.getvalue()
        assert code == baseline_code
        assert text.startswith(baseline)
        assert "stopped with RuntimeError" in text
        assert "boom" not in text
        assert "Question 1 of 2" in text

    def test_with_no_semantic_check_the_output_the_files_and_the_code_are_todays(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = CheckProject(tmp_path)
        self._break_a_link(project)
        today_code, today = project.run()
        before = project.snapshot()
        console, out = self._console(monkeypatch, tty=False)

        code = SpecCheck(project.roots(), console=console).check()

        assert code == today_code
        assert out.getvalue() == today
        assert project.snapshot() == before
