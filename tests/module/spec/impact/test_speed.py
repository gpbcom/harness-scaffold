from __future__ import annotations

# Standard library imports
from pathlib import Path
from time import perf_counter

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from tests.module.spec.impact.helpers import ImpactProject


class TestSpeed:
    PAGE_COUNT = 1000
    TICKET_COUNT = 500
    LIMIT_S = 15.0

    def test_a_thousand_pages_and_500_tickets_are_listed_in_under_15_seconds(self, tmp_path: Path) -> None:
        """Check the budget of UC-F4-10 with the margin the Measure of NFR-PERF-03 allows.

        The Proposed budget is 10 seconds for about 1,000 pages and 500 tickets. The Measure of NFR-PERF-03 lets a run
        reach 50 percent above a budget before it is a failure, the margin ``tests/module/spec/check/test_speed.py``
        takes too: 15 seconds.
        """
        project = ImpactProject(tmp_path)
        project.add_pages(self.PAGE_COUNT)
        for number in range(self.TICKET_COUNT):
            ticket = f"T9.{number:03d}"
            project.write_ticket(ticket, f"# {ticket}\n\nIt changes BR-F4-01.\n")
            project.write_plan(ticket, [{"id": "K01", "title": "Work", "brief": "Change BR-F4-01."}])
        flow = project.impact()

        started = perf_counter()
        code = flow.impact(["BR-F4-01"])
        elapsed_s = perf_counter() - started

        assert code == ExitCode.SUCCESS
        assert len(project.stream.getvalue().splitlines()) == self.PAGE_COUNT + 2 * self.TICKET_COUNT
        assert elapsed_s < self.LIMIT_S
