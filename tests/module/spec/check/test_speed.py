from __future__ import annotations

# Standard library imports
from pathlib import Path
from time import perf_counter

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from tests.module.spec.check.helpers import CheckProject


class TestSpeed:
    PAGE_COUNT = 1000
    LIMIT_S = 15.0

    def test_a_thousand_pages_with_links_and_citations_are_checked_in_under_15_seconds(self, tmp_path: Path) -> None:
        """Check NFR-PERF-03 with the margin its Measure allows.

        The Proposed budget is 10 seconds for 1,000 pages, and the Measure of the page lets a run reach 50 percent
        above it before it is a failure: 15 seconds.
        """
        project = CheckProject(tmp_path)
        project.add_pages(self.PAGE_COUNT)
        flow = project.flow()

        started = perf_counter()
        code = flow.check()
        elapsed_s = perf_counter() - started

        assert code == ExitCode.SUCCESS
        assert project.probe.output.getvalue() == ""
        assert elapsed_s < self.LIMIT_S
