from __future__ import annotations

# Standard library imports
from typing import List, Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.adoption.screen.draft.enums import DraftOutcome
from hscaffold.model.module.adoption.screen.draft.result.result import DraftResult
from hscaffold.module.adoption.screen.spec.report.report import DrawingReport
from tests.module.lifecycle.tty import TtyProbe


class TestReport:
    PAGE = "docs/specs/02-functional/f04-specifications/screens/s-f4-01-shop-screen.md"
    AGENT_NEEDED = "An AI coding tool is needed to draw the rest of each page."

    def _result(
        self, outcome: DraftOutcome, route: str = "/", page: Optional[str] = PAGE, waiting_items: int = 0
    ) -> DraftResult:
        findings = []
        if outcome == DraftOutcome.REFUSED:
            findings = [{"line": 3, "statement": "The list is sorted.", "cause": "no-source"}]
        return DraftResult.model_validate(
            {
                "interface": "shop",
                "route": route,
                "outcome": outcome,
                "page": page,
                "waiting_items": waiting_items,
                "findings": findings,
            }
        )

    def _report(self) -> Tuple[DrawingReport, TtyProbe]:
        probe = TtyProbe(interactive=False)
        return DrawingReport(TerminalConsole(probe=probe)), probe

    def _results(self) -> List[DraftResult]:
        return [
            self._result(DraftOutcome.WRITTEN, "/", waiting_items=3),
            self._result(DraftOutcome.SKELETON, "/a/", waiting_items=1),
            self._result(DraftOutcome.PROPOSAL, "/b/", waiting_items=1),
            self._result(DraftOutcome.REFUSED, "/c/", page=None),
            self._result(DraftOutcome.UNCHANGED, "/d/", waiting_items=2),
        ]

    @pytest.mark.parametrize("outcome", list(DraftOutcome))
    def test_every_outcome_has_a_label(self, outcome: DraftOutcome) -> None:
        assert DrawingReport.LABELS[outcome]

    @pytest.mark.parametrize("outcome", [DraftOutcome.WRITTEN, DraftOutcome.PROPOSAL, DraftOutcome.UNCHANGED])
    def test_a_result_line_names_the_label_the_route_and_the_page(self, outcome: DraftOutcome) -> None:
        report, _ = self._report()

        line = report.result_line(self._result(outcome, "/users/"))

        assert DrawingReport.LABELS[outcome] in line
        assert "/users/" in line
        assert self.PAGE in line

    def test_a_refused_result_line_names_each_finding(self) -> None:
        report, _ = self._report()

        line = report.result_line(self._result(DraftOutcome.REFUSED, "/c/", page=None))

        assert DrawingReport.LABELS[DraftOutcome.REFUSED] in line
        assert "/c/" in line
        assert "line 3: The list is sorted." in line

    def test_the_counts_line_counts_written_refused_and_waiting(self) -> None:
        report, _ = self._report()

        line = report.counts_line(self._results())

        assert line == "3 pages written, 1 refused, 7 statements waiting for confirmation."

    @pytest.mark.parametrize("agent_needed", [True, False])
    def test_the_results_are_printed_then_the_counts_then_the_need_of_a_tool(self, agent_needed: bool) -> None:
        report, probe = self._report()
        results = self._results()

        report.print_results(results, agent_needed)

        output = "".join(probe.output.getvalue().split())
        positions = [output.index("".join(result.route.split())) for result in results[1:]]
        assert positions == sorted(positions)
        counts = output.index("".join(report.counts_line(results).split()))
        assert counts > positions[-1]
        needed = "".join(self.AGENT_NEEDED.split())
        assert (needed in output) is agent_needed
        if agent_needed:
            assert output.index(needed) > counts

    def test_the_text_that_asks_for_a_tool_is_pinned(self) -> None:
        assert DrawingReport.AGENT_NEEDED == self.AGENT_NEEDED
