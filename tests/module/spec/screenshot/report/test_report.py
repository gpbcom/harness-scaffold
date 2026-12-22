from __future__ import annotations

import io
import json
from typing import List, Optional, Tuple

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.spec.screenshot.enums import ScreenshotOutcome, ScreenshotReportFormat
from hscaffold.model.module.spec.screenshot.result.result import ScreenshotResult
from hscaffold.module.spec.screenshot.report.report import ScreenshotReport


class TestScreenshotReport:
    SUMMARY_TEMPLATE = "Screenshots: {} written, {} kept, {} not captured, {} failed."

    def _report(self) -> Tuple[ScreenshotReport, io.StringIO]:
        out = io.StringIO()
        keys = io.StringIO()
        probe = ModeProbe(
            environment={"COLUMNS": "200", "NO_COLOR": "1", "TERM": "xterm-256color"}, stdout=out, stdin=keys
        )
        return ScreenshotReport(TerminalConsole(probe)), out

    def _result(
        self,
        outcome: ScreenshotOutcome,
        path: str = "docs/screenshots/s-f6-01-default-desktop-light.png",
        message: Optional[str] = None,
        persona: Optional[str] = None,
    ) -> ScreenshotResult:
        return ScreenshotResult(
            path=path,
            screen="S-F6-01",
            state="default",
            persona=persona,
            device="desktop",
            theme="light",
            outcome=outcome,
            message=message,
        )

    def _text(self, results: List[ScreenshotResult], problems: List[str]) -> List[str]:
        report, out = self._report()
        report.write_screenshots(results, problems, ScreenshotReportFormat.TEXT)
        return out.getvalue().splitlines()

    def test_each_result_is_one_line_of_its_outcome_and_path_in_order(self) -> None:
        results = [
            self._result(ScreenshotOutcome.WRITTEN, path="a.png"),
            self._result(ScreenshotOutcome.KEPT, path="b.png"),
            self._result(ScreenshotOutcome.NOT_CAPTURED, path="c.png"),
            self._result(ScreenshotOutcome.FAILED, path="d.png"),
        ]
        lines = self._text(results, [])
        assert lines[:4] == [
            "written a.png",
            "kept b.png",
            "not-captured c.png",
            "failed d.png",
        ]

    def test_a_result_with_a_message_ends_in_the_message(self) -> None:
        lines = self._text([self._result(ScreenshotOutcome.FAILED, path="a.png", message="The page crashed.")], [])
        assert lines[0] == "failed a.png: The page crashed."

    def test_each_problem_is_a_line_after_the_results_and_before_the_summary(self) -> None:
        problem = "S-F6-02 has no States table."
        lines = self._text([self._result(ScreenshotOutcome.WRITTEN, path="a.png")], [problem])
        assert any(problem in line for line in lines)
        summary = self.SUMMARY_TEMPLATE.format(1, 0, 0, 0)
        assert lines.index(summary) > max(index for index, line in enumerate(lines) if problem in line) > 0

    def test_the_summary_counts_each_outcome_and_comes_last(self) -> None:
        results = [
            self._result(ScreenshotOutcome.WRITTEN, path="a.png"),
            self._result(ScreenshotOutcome.WRITTEN, path="b.png"),
            self._result(ScreenshotOutcome.KEPT, path="c.png"),
            self._result(ScreenshotOutcome.NOT_CAPTURED, path="d.png"),
            self._result(ScreenshotOutcome.FAILED, path="e.png"),
            self._result(ScreenshotOutcome.FAILED, path="f.png"),
        ]
        assert self._text(results, [])[-1] == self.SUMMARY_TEMPLATE.format(2, 1, 1, 2)

    def test_no_result_gives_a_zero_summary(self) -> None:
        assert self._text([], []) == [self.SUMMARY_TEMPLATE.format(0, 0, 0, 0)]

    def test_the_json_form_is_one_document_with_the_keys_of_the_interface(self) -> None:
        report, out = self._report()
        results = [
            self._result(ScreenshotOutcome.WRITTEN, path="a.png", persona="U05"),
            self._result(ScreenshotOutcome.FAILED, path="b.png", message="Broken."),
            self._result(ScreenshotOutcome.NOT_CAPTURED, path="c.png"),
        ]
        report.write_screenshots(results, ["S-F6-02 skipped."], ScreenshotReportFormat.JSON)
        data = json.loads(out.getvalue())
        assert set(data) == {"screenshots", "problems", "written", "kept", "not-captured", "failed"}
        assert data["problems"] == ["S-F6-02 skipped."]
        assert (data["written"], data["kept"], data["not-captured"], data["failed"]) == (1, 0, 1, 1)
        assert data["screenshots"] == [result.model_dump(mode="json", by_alias=True) for result in results]

    def test_the_json_form_prints_no_text_summary(self) -> None:
        report, out = self._report()
        report.write_screenshots([self._result(ScreenshotOutcome.WRITTEN)], [], ScreenshotReportFormat.JSON)
        assert "Screenshots:" not in out.getvalue()
