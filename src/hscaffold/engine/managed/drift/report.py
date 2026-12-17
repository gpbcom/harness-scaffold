from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.view.view import TerminalView
from hscaffold.model.engine.managed.drift.finding.enums import DriftState
from hscaffold.model.engine.managed.drift.report.report import DriftReport


class DriftReportPrinter(TerminalView[DriftReport]):
    """Prints a drift report through the terminal console, the drift block of S-F3-02.

    Attributes:
        NO_DRIFT (str): The only line written for a clean report.
        REASONS (Dict[DriftState, str]): The reason written for each state.
        FIXES (Dict[DriftState, str]): The fix written after each state.
        console (TerminalConsole): The console that writes.
        logger (Logger): The logger of the class.
    """

    NO_DRIFT: ClassVar[str] = "No drift."
    REASONS: ClassVar[Dict[DriftState, str]] = {
        DriftState.DRIFTED: "edited by hand",
        DriftState.MISSING: "missing",
        DriftState.UNREADABLE: "unreadable",
    }
    FIXES: ClassVar[Dict[DriftState, str]] = {
        DriftState.DRIFTED: "Move the change to .hscaffold/overrides/, then run hscaffold upgrade.",
        DriftState.MISSING: "Run hscaffold upgrade.",
        DriftState.UNREADABLE: "Make the file readable, then run the check again.",
    }

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the printer.

        Args:
            console (Optional[TerminalConsole]): The console to write to, or ``None`` for a new one.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__(console)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def display(self, report: DriftReport) -> None:
        """Print a drift report.

        Args:
            report (DriftReport): The report to print.

        Notes:
            - A clean report writes ``No drift.`` and nothing else.
            - Otherwise each finding gets a failed line, then a next-step line with its fix.
            - The exit code is the report's own ``exit_code``.
        """
        if report.is_clean:
            self.console.write(self.NO_DRIFT)
            self.logger.info("Printed a clean drift report.")
            return
        for finding in report.findings:
            text = f"{finding.path}: {self.REASONS[finding.state]}"
            if finding.detail is not None:
                text += f" ({finding.detail})"
            self.console.line(LineKind.FAILED, text)
            self.console.line(LineKind.NEXT_STEP, self.FIXES[finding.state])
        self.logger.info("Printed %d drift findings.", len(report.findings))
