from __future__ import annotations

import io
import json
from typing import List, Optional, Tuple

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.spec.mockup.enums import MockupOutcome, MockupReportFormat
from hscaffold.model.module.spec.mockup.result.result import MockupResult
from hscaffold.module.spec.mockup.report.report import MockupReport


class TestMockupReport:
    SUMMARY_TEMPLATE = "Mock-ups: {} written, {} kept, {} skeleton, {} failed."

    def _report(self) -> Tuple[MockupReport, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO()
        probe = ModeProbe(
            environment={"COLUMNS": "200", "NO_COLOR": "1", "TERM": "xterm-256color"}, stdout=out, stdin=keys
        )
        return MockupReport(TerminalConsole(probe)), out

    def _result(
        self,
        outcome: MockupOutcome,
        path: str = "docs/mockups/f06/states/s-f6-01-pipeline-empty-desktop.html",
        message: Optional[str] = None,
        persona: Optional[str] = None,
    ) -> MockupResult:
        return MockupResult(
            path=path,
            screen="S-F6-01",
            state="empty",
            device="desktop",
            persona=persona,
            outcome=outcome,
            message=message,
        )

    def _text(self, results: List[MockupResult], problems: List[str]) -> List[str]:
        report, out = self._report()
        report.write_results(results, problems, MockupReportFormat.TEXT)
        return out.getvalue().splitlines()

    def test_each_result_is_one_line_of_its_outcome_and_path_in_order(self) -> None:
        results = [
            self._result(MockupOutcome.WRITTEN, path="a.html"),
            self._result(MockupOutcome.KEPT, path="b.html"),
            self._result(MockupOutcome.FAILED, path="c.html"),
        ]
        lines = self._text(results, [])
        assert lines[:3] == ["written  a.html", "kept  b.html", "failed  c.html"]

    def test_a_result_with_a_message_is_followed_by_an_indented_message_line(self) -> None:
        results = [
            self._result(MockupOutcome.FAILED, path="a.html", message="The console printed an error."),
            self._result(MockupOutcome.WRITTEN, path="b.html"),
        ]
        lines = self._text(results, [])
        assert lines[:3] == ["failed  a.html", "  The console printed an error.", "written  b.html"]

    def test_each_problem_is_a_skipped_line_after_the_results(self) -> None:
        lines = self._text(
            [self._result(MockupOutcome.WRITTEN, path="a.html")],
            ["S-F6-02 has no States table.", "S-F6-03 names an unknown persona."],
        )
        assert lines[1:3] == ["skipped  S-F6-02 has no States table.", "skipped  S-F6-03 names an unknown persona."]

    def test_the_summary_counts_each_outcome(self) -> None:
        results = [
            self._result(MockupOutcome.WRITTEN, path="a.html"),
            self._result(MockupOutcome.WRITTEN, path="b.html"),
            self._result(MockupOutcome.KEPT, path="c.html"),
            self._result(MockupOutcome.SKELETON, path="d.html"),
            self._result(MockupOutcome.FAILED, path="e.html"),
        ]
        lines = self._text(results, ["S-F6-02 skipped."])
        assert self.SUMMARY_TEMPLATE.format(2, 1, 1, 1) in lines
        assert lines.index(self.SUMMARY_TEMPLATE.format(2, 1, 1, 1)) > lines.index("skipped  S-F6-02 skipped.")

    def test_the_skeleton_note_follows_the_summary_when_there_is_a_skeleton(self) -> None:
        lines = self._text([self._result(MockupOutcome.SKELETON)], [])
        assert lines[-2:] == [self.SUMMARY_TEMPLATE.format(0, 0, 1, 0), MockupReport.SKELETON_NOTE]

    def test_the_skeleton_note_is_absent_without_a_skeleton(self) -> None:
        lines = self._text([self._result(MockupOutcome.WRITTEN)], [])
        assert lines[-1] == self.SUMMARY_TEMPLATE.format(1, 0, 0, 0)
        assert MockupReport.SKELETON_NOTE not in lines

    def test_no_result_gives_a_zero_summary(self) -> None:
        assert self._text([], []) == [self.SUMMARY_TEMPLATE.format(0, 0, 0, 0)]

    def test_the_json_form_is_one_object_of_mockups_and_problems(self) -> None:
        report, out = self._report()
        results = [
            self._result(MockupOutcome.WRITTEN, path="a.html", persona="U05"),
            self._result(MockupOutcome.FAILED, path="b.html", message="Broken."),
        ]
        report.write_results(results, ["S-F6-02 skipped."], MockupReportFormat.JSON)
        data = json.loads(out.getvalue())
        assert set(data) == {"mockups", "problems"}
        assert data["problems"] == ["S-F6-02 skipped."]
        assert data["mockups"] == [
            {
                "path": "a.html",
                "screen": "S-F6-01",
                "state": "empty",
                "device": "desktop",
                "persona": "U05",
                "outcome": "written",
                "message": None,
            },
            {
                "path": "b.html",
                "screen": "S-F6-01",
                "state": "empty",
                "device": "desktop",
                "persona": None,
                "outcome": "failed",
                "message": "Broken.",
            },
        ]

    def test_the_json_form_prints_no_text_summary(self) -> None:
        report, out = self._report()
        report.write_results([self._result(MockupOutcome.SKELETON)], [], MockupReportFormat.JSON)
        assert "Mock-ups:" not in out.getvalue()
        assert MockupReport.SKELETON_NOTE not in out.getvalue()
