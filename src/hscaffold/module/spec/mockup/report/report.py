from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.spec.mockup.enums import MockupOutcome, MockupReportFormat
from hscaffold.model.module.spec.mockup.result.result import MockupResult


class MockupReport:
    """Write the report of a mock-up run, in text or JSON.

    Attributes:
        SKELETON_NOTE (ClassVar[str]): The note printed after the summary when a skeleton was drawn.
        console (TerminalConsole): The console the report is written through.
        logger (Logger): Logger instance.
    """

    SKELETON_NOTE: ClassVar[str] = (
        "An AI coding tool is needed to fill the skeleton mock-ups: add one to ai-tools in harness.yaml."
    )

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Initialise the report.

        Args:
            console (TerminalConsole): The console the report is written through.
            logger (Optional[Logger]): Logger instance.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _count(self, results: Sequence[MockupResult], outcome: MockupOutcome) -> int:
        """Count the results of one outcome.

        Args:
            results (Sequence[MockupResult]): The results.
            outcome (MockupOutcome): The outcome to count.

        Returns:
            int: The number of results with that outcome.
        """
        return len([item for item in results if item.outcome == outcome])

    def _write_text(self, results: Sequence[MockupResult], problems: Sequence[str]) -> None:
        """Write the text form of the report.

        Args:
            results (Sequence[MockupResult]): The results, in order.
            problems (Sequence[str]): The screens skipped, with the reason.
        """
        self.logger.debug("Writing the text form of the report.")
        for item in results:
            self.console.write(f"{item.outcome.value}  {item.path}")
            if item.message:
                self.console.write(f"  {item.message}")
        for problem in problems:
            self.console.write(f"skipped  {problem}")
        written = self._count(results, MockupOutcome.WRITTEN)
        kept = self._count(results, MockupOutcome.KEPT)
        skeleton = self._count(results, MockupOutcome.SKELETON)
        failed = self._count(results, MockupOutcome.FAILED)
        self.console.write(f"Mock-ups: {written} written, {kept} kept, {skeleton} skeleton, {failed} failed.")
        if skeleton > 0:
            self.console.write(self.SKELETON_NOTE)

    def _write_json(self, results: Sequence[MockupResult], problems: Sequence[str]) -> None:
        """Write the JSON form of the report.

        Args:
            results (Sequence[MockupResult]): The results, in order.
            problems (Sequence[str]): The screens skipped, with the reason.
        """
        self.logger.debug("Writing the JSON form of the report.")
        mockups: List[Dict[str, Optional[str]]] = [
            {
                "path": item.path,
                "screen": item.screen,
                "state": item.state,
                "device": item.device,
                "persona": item.persona,
                "outcome": item.outcome.value,
                "message": item.message,
            }
            for item in results
        ]
        report = {"mockups": mockups, "problems": list(problems)}
        self.console.write(json.dumps(report, sort_keys=True, indent=2, ensure_ascii=True))

    ############################
    # Publicly Exposed Methods #
    ############################

    def write_results(
        self, results: Sequence[MockupResult], problems: Sequence[str], report_format: MockupReportFormat
    ) -> None:
        """Write the report of one run.

        Args:
            results (Sequence[MockupResult]): The results, in order.
            problems (Sequence[str]): The screens skipped, with the reason.
            report_format (MockupReportFormat): The format of the report.

        Notes:
            - The JSON form prints no summary and no note.
        """
        self.logger.info(
            "Reporting %d mock-ups (%d written, %d kept, %d skeleton, %d failed) and %d skipped screens.",
            len(results),
            self._count(results, MockupOutcome.WRITTEN),
            self._count(results, MockupOutcome.KEPT),
            self._count(results, MockupOutcome.SKELETON),
            self._count(results, MockupOutcome.FAILED),
            len(problems),
        )
        match report_format:
            case MockupReportFormat.JSON:
                self._write_json(results, problems)
            case MockupReportFormat.TEXT:
                self._write_text(results, problems)
