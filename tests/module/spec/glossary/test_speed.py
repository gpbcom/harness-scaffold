from __future__ import annotations

import logging
from pathlib import Path
from time import perf_counter

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.spec.check.check import SpecCheck
from hscaffold.module.spec.glossary.check.check import GlossaryCheck
from hscaffold.module.spec.glossary.drift.drift import DriftCheck
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.check.helpers import CheckProject


class TestSpeed:
    PAGE_COUNT = 1000
    TERM_COUNT = 50
    LIMIT_S = 15.0
    DEBUG_MAX = 1000
    PAGE = CheckProject.DECISION

    def _glossary(self, project: CheckProject) -> None:
        rows = [
            f"| thing{number:02d} unit | Definition {number}. | thing{number:02d} piece, thing{number:02d} part |"
            for number in range(self.TERM_COUNT)
        ]
        table = "\n".join(["| Term | Definition | Also called |", "|---|---|---|", *rows])
        project.replace(self.PAGE, "Filled in.", f"Filled in.\n\n{table}")

    def test_a_thousand_pages_and_fifty_terms_are_checked_in_under_15_seconds(self, tmp_path: Path) -> None:
        """Check NFR-PERF-03 with the margin its Measure allows.

        The Proposed budget is 10 seconds for 1,000 pages, and the Measure of the page lets a run reach 50 percent
        above it before it is a failure: 15 seconds.
        """
        project = CheckProject(tmp_path)
        project.add_pages(self.PAGE_COUNT)
        self._glossary(project)
        probe = TtyProbe(interactive=False)
        flow = SpecCheck(
            project.roots(),
            console=TerminalConsole(probe=probe),
            checks=[GlossaryCheck(self.PAGE), DriftCheck(self.PAGE)],
        )

        started = perf_counter()
        code = flow.check()
        elapsed_s = perf_counter() - started

        assert code == ExitCode.SUCCESS
        assert elapsed_s < self.LIMIT_S

    def test_the_debug_records_grow_with_the_pages_not_the_words(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        project = CheckProject(tmp_path)
        self._glossary(project)
        filler = " ".join(f"word{number} thing01 units" for number in range(2000))
        project.write(f"{CheckProject.RULES}/br-f4-900-wordy.md", f"# Wordy\n\n{filler}\n")
        flow = SpecCheck(
            project.roots(),
            console=TerminalConsole(probe=TtyProbe(interactive=False)),
            checks=[GlossaryCheck(self.PAGE), DriftCheck(self.PAGE)],
        )

        with caplog.at_level(logging.DEBUG, logger="hscaffold"):
            flow.check()

        debug = [record for record in caplog.records if record.levelno == logging.DEBUG]
        assert len(debug) < self.DEBUG_MAX
