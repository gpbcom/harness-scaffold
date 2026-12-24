from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, Mapping, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.module.adoption.screen.draft.enums import DraftOutcome
from hscaffold.model.module.adoption.screen.draft.result.result import DraftResult


class DrawingReport:
    """Write the report of the drawing of the screen specifications (S-F10-01).

    Attributes:
        LABELS (ClassVar[Dict[DraftOutcome, str]]): The words of each outcome.
        AGENT_NEEDED (ClassVar[str]): The line printed when no AI coding tool is configured.
        console (TerminalConsole): The console the report is written through.
        logger (Logger): Logger instance.

    Notes:
        - A statement of a refused draft is printed but **never logged**, since it may quote the text of a page.
    """

    LABELS: ClassVar[Dict[DraftOutcome, str]] = {
        DraftOutcome.PROPOSAL: "proposal written for",
        DraftOutcome.REFUSED: "refused",
        DraftOutcome.SKELETON: "skeleton written",
        DraftOutcome.UNCHANGED: "unchanged",
        DraftOutcome.UNOWNED: "no screens owner, not drawn",
        DraftOutcome.WRITTEN: "written",
    }
    AGENT_NEEDED: ClassVar[str] = "An AI coding tool is needed to draw the rest of each page."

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

    def _kind(self, outcome: DraftOutcome) -> LineKind:
        """Give the kind of the line of an outcome.

        Args:
            outcome (DraftOutcome): The outcome.

        Returns:
            LineKind: The kind of line.
        """
        match outcome:
            case DraftOutcome.WRITTEN | DraftOutcome.SKELETON | DraftOutcome.PROPOSAL:
                kind = LineKind.DONE
            case DraftOutcome.REFUSED:
                kind = LineKind.REFUSED
            case DraftOutcome.UNCHANGED | DraftOutcome.UNOWNED:
                kind = LineKind.SKIPPED
        self.logger.debug("A %s result is a %s line.", outcome.value, kind.value)
        return kind

    ############################
    # Publicly Exposed Methods #
    ############################

    def result_line(self, result: DraftResult, proposal: Optional[str] = None) -> str:
        """Describe what was done with one screen.

        Args:
            result (DraftResult): The result of the screen.
            proposal (Optional[str]): The root-relative path of the proposal written for the page.

        Returns:
            str: The outcome, route, page and proposal, then one line per finding of a refused page.
        """
        line = f"{self.LABELS[result.outcome]}: {result.route}"
        if result.page:
            line += f" ({result.page})"
        if proposal:
            line += f"\nproposal: {proposal}"
        if result.outcome == DraftOutcome.REFUSED:
            line += "".join(f"\nline {finding.line}: {finding.statement}" for finding in result.findings)
        self.logger.debug("Described a %s result.", result.outcome.value)
        return line

    def counts_line(self, results: Sequence[DraftResult]) -> str:
        """Count the pages written and refused, and the statements that wait.

        Args:
            results (Sequence[DraftResult]): The results.

        Returns:
            str: The counts line.
        """
        written = (DraftOutcome.WRITTEN, DraftOutcome.SKELETON, DraftOutcome.PROPOSAL)
        pages = sum(1 for result in results if result.outcome in written)
        refused = sum(1 for result in results if result.outcome == DraftOutcome.REFUSED)
        waiting = sum(result.waiting_items for result in results)
        self.logger.debug("Counted %d results.", len(results))
        return f"{pages} pages written, {refused} refused, {waiting} statements waiting for confirmation."

    def print_results(
        self, results: Sequence[DraftResult], agent_needed: bool, proposals: Optional[Mapping[str, str]] = None
    ) -> None:
        """Print one line per screen, the counts, and the need of an AI coding tool.

        Args:
            results (Sequence[DraftResult]): The results, in order.
            agent_needed (bool): Whether no AI coding tool is configured.
            proposals (Optional[Mapping[str, str]]): The path of each proposal, by the path of its page.
        """
        for result in results:
            proposal = proposals.get(result.page) if proposals and result.page else None
            self.console.line(self._kind(result.outcome), self.result_line(result, proposal))
        self.console.line(LineKind.INFORMATION, self.counts_line(results))
        if agent_needed:
            self.console.line(LineKind.NEXT_STEP, self.AGENT_NEEDED)
        self.logger.info("Wrote the drawing report of %d screens.", len(results))
