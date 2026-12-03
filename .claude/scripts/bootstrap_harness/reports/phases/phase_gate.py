from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Iterable, List, Optional, Set

# First-party imports
from bootstrap_harness.reports.phases.phase_numbers import PhaseNumbers
from bootstrap_harness.reports.phases.phase_report_checker import PhaseReportChecker
from bootstrap_harness.reports.phases.phase_report_files import PhaseReportFiles


class PhaseGate:
    """The start rule of a later phase: a done phase needs its valid harness-efficiency report first (TKT-30).

    Attributes:
        numbers (PhaseNumbers): The phases of the tickets.
        checker (PhaseReportChecker): The shape of a report.
        files (PhaseReportFiles): Where the reports are.
        logger (Logger): Logger instance.

    Notes:
        Shared by ``efficiency.py check`` and the start rule of ``tickets.py check``, so that both judge a report the
        same way.
    """

    def __init__(
        self,
        numbers: Optional[PhaseNumbers] = None,
        checker: Optional[PhaseReportChecker] = None,
        files: Optional[PhaseReportFiles] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the gate.

        Args:
            numbers (Optional[PhaseNumbers]): The phases of the tickets.
            checker (Optional[PhaseReportChecker]): The shape of a report.
            files (Optional[PhaseReportFiles]): Where the reports are.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.numbers = numbers if numbers else PhaseNumbers()
        self.checker = checker if checker else PhaseReportChecker()
        self.files = files if files else PhaseReportFiles(self.checker)

    ############################
    # Publicly Exposed Methods #
    ############################

    def gate_problems(
        self, root: Path, tickets: Iterable[str], done: Set[str], ticket: str, ref: Optional[str] = None
    ) -> List[str]:
        """Return why ``ticket`` may not start for want of the report of an earlier done phase.

        Args:
            root (Path): The checkout.
            tickets (Iterable[str]): Every ticket of the graph.
            done (Set[str]): The tickets that are done.
            ticket (str): The ticket that wants to start.
            ref (Optional[str]): The reference (``origin/develop``) where a merged report counts.

        Returns:
            List[str]: One sentence per problem, empty when the ticket may start.

        Notes:
            A ticket of the same phase, or of an earlier one, is never held: only a later phase waits for the
            analysis. The report counts when it is valid in the checkout ``root``, or as committed on ``ref``: the
            shared branch of the running tickets may not have followed ``develop`` yet when the report is merged.
        """
        number = self.numbers.phase_of(ticket)
        if number is None:
            return []
        found: List[str] = []
        for finished in self.numbers.done_phases(tickets, done):
            if finished >= number:
                continue
            merged = self.files.committed_text(root, ref, finished) if ref else ""
            if merged and not self.checker.report_problems(merged, finished):
                continue
            for problem in self.files.file_problems(root, finished):
                found.append(
                    f"P{finished} is done, so {ticket} of P{number} waits for its harness-efficiency report: {problem}"
                )
        self.logger.debug("%s waits for %d report problems.", ticket, len(found))
        return found
