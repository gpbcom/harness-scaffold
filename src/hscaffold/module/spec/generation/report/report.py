from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional, Sequence

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.model.module.spec.generation.ledger.entry.entry import GenerationEntry


class GenerationReport:
    """Write what a generation run did, as plain lines.

    Attributes:
        NOTHING_TEXT (ClassVar[str]): The line printed when no item is pending, with the record's path to fill in.
        NO_PROPOSAL_TEXT (ClassVar[str]): The line printed when the record proposes nothing.
        PROPOSAL_HEADING (ClassVar[str]): The heading printed above the proposals.
        console (TerminalConsole): The console the report is written through.
        logger (Logger): The logger of the report.

    Notes:
        - **No answer, statement or page text is ever logged**, only counts.
    """

    NOTHING_TEXT: ClassVar[str] = "Nothing to generate: every item of {record} has its page."
    NO_PROPOSAL_TEXT: ClassVar[str] = "Proposed items to confirm: None"
    PROPOSAL_HEADING: ClassVar[str] = "Proposed items to confirm:"

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the report.

        Args:
            console (TerminalConsole): The console the report is written through.
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def write_pages(
        self,
        created: Sequence[GenerationEntry],
        updated: Sequence[GenerationEntry],
        further: Sequence[GenerationEntry] = (),
    ) -> None:
        """Print one line per page the run made or rewrote.

        Args:
            created (Sequence[GenerationEntry]): The pages made by this run.
            updated (Sequence[GenerationEntry]): The pages of an earlier run that this run rewrote.
            further (Sequence[GenerationEntry]): The pages a writer made beyond the listed ones.
        """
        self.logger.info(
            "Reporting %d created, %d updated and %d further pages.", len(created), len(updated), len(further)
        )
        for entry in created:
            self.console.write(f"created {entry.spec_id} {entry.path}")
        for entry in updated:
            self.console.write(f"updated {entry.spec_id} {entry.path}")
        for entry in further:
            self.console.write(f"further {entry.spec_id} {entry.path}")

    def write_proposed(self, record: InterviewRecord) -> None:
        """Print the proposals of the record, which the person still has to confirm.

        Args:
            record (InterviewRecord): The record the pages come from.
        """
        proposals = record.proposals
        self.logger.info("Reporting %d proposals.", len(proposals))
        if not proposals:
            self.console.write(self.NO_PROPOSAL_TEXT)
            return
        self.console.write(self.PROPOSAL_HEADING)
        for answer in proposals:
            self.console.write(f"- {answer.id} {answer.question}")

    def write_refusal(self, path: str, reasons: Sequence[str]) -> None:
        """Print a page that stays refused, with each reason.

        Args:
            path (str): The path of the page.
            reasons (Sequence[str]): The unsourced statements or the findings.
        """
        self.logger.info("Reporting the refusal of a page with %d reasons.", len(reasons))
        self.console.write(f"refused {path}")
        for reason in reasons:
            self.console.write(f"  - {reason}")

    def write_nothing(self, record: str) -> None:
        """Print that every item already has its page.

        Args:
            record (str): The path of the record.
        """
        self.logger.info("Nothing to generate.")
        self.console.write(self.NOTHING_TEXT.format(record=record))
