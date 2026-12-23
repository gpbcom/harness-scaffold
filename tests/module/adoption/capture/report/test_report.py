from __future__ import annotations

import io
from typing import List, Optional, Tuple

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.adoption.capture.enums import ApplicationShotOutcome
from hscaffold.model.module.adoption.capture.result.result import ApplicationShotResult
from hscaffold.module.adoption.capture.report.report import ApplicationCaptureReport


class TestApplicationCaptureReport:
    SUMMARY_TEMPLATE = (
        "Screenshots of the application: {} taken, {} unchanged, {} failed, {} not reached, {} refused, "
        "{} not captured."
    )

    def _report(self) -> Tuple[ApplicationCaptureReport, io.StringIO]:
        out = io.StringIO()
        probe = ModeProbe(
            environment={"COLUMNS": "400", "NO_COLOR": "1", "TERM": "xterm-256color"},
            stdout=out,
            stdin=io.StringIO(),
        )
        return ApplicationCaptureReport(TerminalConsole(probe)), out

    def _result(
        self,
        outcome: ApplicationShotOutcome,
        path: str = "docs/shots/application/home-default-desktop-light.png",
        account: Optional[str] = None,
        cause: Optional[str] = None,
    ) -> ApplicationShotResult:
        kept = (ApplicationShotOutcome.TAKEN, ApplicationShotOutcome.UNCHANGED)
        return ApplicationShotResult(
            path=path,
            screen="Home",
            route="/",
            state="default",
            account=account,
            device="desktop",
            theme="light",
            outcome=outcome,
            cause=cause if cause or outcome in kept else "The page did not load.",
        )

    @pytest.mark.parametrize(
        ("outcome", "label"),
        [
            (ApplicationShotOutcome.TAKEN, "taken"),
            (ApplicationShotOutcome.UNCHANGED, "unchanged"),
        ],
    )
    def test_a_kept_shot_is_described_by_label_path_origin_and_account(
        self, outcome: ApplicationShotOutcome, label: str
    ) -> None:
        report, _ = self._report()
        line = report.describe(self._result(outcome, path="a.png"))
        assert line == f"{label}: a.png (origin application, account none)"

    @pytest.mark.parametrize(
        ("outcome", "label"),
        [
            (ApplicationShotOutcome.FAILED, "failed"),
            (ApplicationShotOutcome.NOT_REACHED, "not reached"),
            (ApplicationShotOutcome.REFUSED, "refused"),
            (ApplicationShotOutcome.NOT_CAPTURED, "not captured"),
        ],
    )
    def test_a_missed_shot_is_described_with_its_account_and_cause(
        self, outcome: ApplicationShotOutcome, label: str
    ) -> None:
        report, _ = self._report()
        line = report.describe(self._result(outcome, path="a.png", account="admin", cause="No such page."))
        assert line == f"{label}: a.png (origin application, account admin). No such page."

    def test_the_summary_counts_each_outcome(self) -> None:
        counts = [
            (ApplicationShotOutcome.TAKEN, 6),
            (ApplicationShotOutcome.UNCHANGED, 5),
            (ApplicationShotOutcome.FAILED, 4),
            (ApplicationShotOutcome.NOT_REACHED, 3),
            (ApplicationShotOutcome.REFUSED, 2),
            (ApplicationShotOutcome.NOT_CAPTURED, 1),
        ]
        results = [self._result(outcome) for outcome, count in counts for _ in range(count)]
        report, _ = self._report()
        assert report.summary(results) == self.SUMMARY_TEMPLATE.format(6, 5, 4, 3, 2, 1)

    def test_the_summary_of_no_result_counts_zero(self) -> None:
        report, _ = self._report()
        assert report.summary([]) == self.SUMMARY_TEMPLATE.format(0, 0, 0, 0, 0, 0)

    def test_the_results_are_the_summary_then_each_missed_shot_in_order(self) -> None:
        results: List[ApplicationShotResult] = [
            self._result(ApplicationShotOutcome.REFUSED, path="a.png"),
            self._result(ApplicationShotOutcome.TAKEN, path="b.png"),
            self._result(ApplicationShotOutcome.NOT_REACHED, path="c.png"),
            self._result(ApplicationShotOutcome.UNCHANGED, path="d.png"),
            self._result(ApplicationShotOutcome.FAILED, path="e.png"),
            self._result(ApplicationShotOutcome.NOT_CAPTURED, path="f.png"),
        ]
        report, out = self._report()
        report.write_results(results)
        assert out.getvalue().splitlines() == [
            report.summary(results),
            *[report.describe(results[index]) for index in (0, 2, 4, 5)],
        ]

    def test_a_run_of_kept_shots_writes_the_summary_alone(self) -> None:
        report, out = self._report()
        report.write_results([self._result(ApplicationShotOutcome.TAKEN)])
        assert out.getvalue().splitlines() == [self.SUMMARY_TEMPLATE.format(1, 0, 0, 0, 0, 0)]
