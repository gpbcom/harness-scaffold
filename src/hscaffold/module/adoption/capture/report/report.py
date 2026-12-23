from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.adoption.capture.enums import ApplicationShotOutcome
from hscaffold.model.module.adoption.capture.result.result import ApplicationShotResult


class ApplicationCaptureReport:
    """Write the report of the screenshots of a running application.

    Attributes:
        ORIGIN (ClassVar[str]): The origin written beside every shot.
        LABELS (ClassVar[Dict[ApplicationShotOutcome, str]]): The words of each outcome, in the order of the summary.
        console (TerminalConsole): The console the report is written through.
        logger (Logger): Logger instance.

    Notes:
        - A cause is written but **never logged**, since it may quote the text of a page.
    """

    ORIGIN: ClassVar[str] = "application"
    LABELS: ClassVar[Dict[ApplicationShotOutcome, str]] = {
        ApplicationShotOutcome.TAKEN: "taken",
        ApplicationShotOutcome.UNCHANGED: "unchanged",
        ApplicationShotOutcome.FAILED: "failed",
        ApplicationShotOutcome.NOT_REACHED: "not reached",
        ApplicationShotOutcome.REFUSED: "refused",
        ApplicationShotOutcome.NOT_CAPTURED: "not captured",
    }

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Initialise the report.

        Args:
            console (TerminalConsole): The console the report is written through.
            logger (Optional[Logger]): Logger instance.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def describe(self, result: ApplicationShotResult) -> str:
        """Describe one shot on one line.

        Args:
            result (ApplicationShotResult): What the run did with the shot.

        Returns:
            str: The outcome, path, origin and account, then the cause when there is one.

        Notes:
            - The line breaks of a cause become spaces, so that a shot stays on one line.
        """
        line = (
            f"{self.LABELS[result.outcome]}: {result.path} (origin {self.ORIGIN}, account {result.account or 'none'})"
        )
        if result.cause:
            line += f". {' '.join(result.cause.splitlines())}"
        self.logger.debug("Described a %s shot.", result.outcome.value)
        return line

    def summary(self, results: Sequence[ApplicationShotResult]) -> str:
        """Count the shots of each outcome.

        Args:
            results (Sequence[ApplicationShotResult]): The results.

        Returns:
            str: The summary line.
        """
        outcomes = [result.outcome for result in results]
        counts = ", ".join(f"{outcomes.count(outcome)} {label}" for outcome, label in self.LABELS.items())
        self.logger.debug("Summarised %d shots.", len(outcomes))
        return f"Screenshots of the application: {counts}."

    def write_results(self, results: Sequence[ApplicationShotResult]) -> None:
        """Write the summary, then each shot that was neither taken nor unchanged.

        Args:
            results (Sequence[ApplicationShotResult]): The results, in order.
        """
        kept = (ApplicationShotOutcome.TAKEN, ApplicationShotOutcome.UNCHANGED)
        lines = [self.summary(results)]
        lines.extend(self.describe(result) for result in results if result.outcome not in kept)
        for line in lines:
            self.console.write(line)
        self.logger.info("Wrote %d lines of the application screenshot report.", len(lines))
