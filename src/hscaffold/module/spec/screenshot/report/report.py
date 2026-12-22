from __future__ import annotations

# Standard library imports
import json
from logging import Logger, getLogger
from typing import Dict, List, Optional, Sequence, Union

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.spec.screenshot.enums import ScreenshotOutcome, ScreenshotReportFormat
from hscaffold.model.module.spec.screenshot.result.result import ScreenshotResult


class ScreenshotReport:
    """Write the report of a screenshot run, in text or JSON.

    Attributes:
        console (TerminalConsole): The console the report is written through.
        logger (Logger): Logger instance.
    """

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

    def _count(self, results: Sequence[ScreenshotResult], outcome: ScreenshotOutcome) -> int:
        """Count the results of one outcome.

        Args:
            results (Sequence[ScreenshotResult]): The results.
            outcome (ScreenshotOutcome): The outcome to count.

        Returns:
            int: The number of results with that outcome.
        """
        return len([item for item in results if item.outcome == outcome])

    def _write_text(self, results: Sequence[ScreenshotResult], problems: Sequence[str]) -> None:
        """Write the text form of the report.

        Args:
            results (Sequence[ScreenshotResult]): The results, in order.
            problems (Sequence[str]): The screens skipped, with the reason.
        """
        self.logger.debug("Writing the text form of the report.")
        for item in results:
            line = f"{item.outcome.value} {item.path}"
            if item.message:
                line += f": {item.message}"
            self.console.write(line)
        for problem in problems:
            self.console.write(problem)
        written = self._count(results, ScreenshotOutcome.WRITTEN)
        kept = self._count(results, ScreenshotOutcome.KEPT)
        skipped = self._count(results, ScreenshotOutcome.NOT_CAPTURED)
        failed = self._count(results, ScreenshotOutcome.FAILED)
        self.console.write(f"Screenshots: {written} written, {kept} kept, {skipped} not captured, {failed} failed.")

    def _write_json(self, results: Sequence[ScreenshotResult], problems: Sequence[str]) -> None:
        """Write the JSON form of the report.

        Args:
            results (Sequence[ScreenshotResult]): The results, in order.
            problems (Sequence[str]): The screens skipped, with the reason.
        """
        self.logger.debug("Writing the JSON form of the report.")
        report: Dict[str, Union[List[Dict[str, Optional[Union[str, int]]]], List[str], int]] = {
            "screenshots": [item.model_dump(mode="json", by_alias=True) for item in results],
            "problems": list(problems),
            "written": self._count(results, ScreenshotOutcome.WRITTEN),
            "kept": self._count(results, ScreenshotOutcome.KEPT),
            "not-captured": self._count(results, ScreenshotOutcome.NOT_CAPTURED),
            "failed": self._count(results, ScreenshotOutcome.FAILED),
        }
        self.console.write(json.dumps(report, sort_keys=True, indent=2, ensure_ascii=True))

    ############################
    # Publicly Exposed Methods #
    ############################

    def write_screenshots(
        self, results: Sequence[ScreenshotResult], problems: Sequence[str], report_format: ScreenshotReportFormat
    ) -> None:
        """Write the report of one run.

        Args:
            results (Sequence[ScreenshotResult]): The results, in order.
            problems (Sequence[str]): The screens skipped, with the reason.
            report_format (ScreenshotReportFormat): The format of the report.

        Notes:
            - The JSON form prints no text summary.
        """
        self.logger.info(
            "Reporting %d screenshots (%d written, %d kept, %d not captured, %d failed) and %d problems.",
            len(results),
            self._count(results, ScreenshotOutcome.WRITTEN),
            self._count(results, ScreenshotOutcome.KEPT),
            self._count(results, ScreenshotOutcome.NOT_CAPTURED),
            self._count(results, ScreenshotOutcome.FAILED),
            len(problems),
        )
        match report_format:
            case ScreenshotReportFormat.JSON:
                self._write_json(results, problems)
            case ScreenshotReportFormat.TEXT:
                self._write_text(results, problems)
