from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Dict, List, Optional, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.core.terminal.output.theme.theme import Theme
from hscaffold.model.module.adoption.ticket.carried.carried import CarriedTicket
from hscaffold.model.module.adoption.ticket.enums import CardCheck, CarrySource, CarryStage
from hscaffold.model.module.adoption.ticket.live.live import LiveRun
from hscaffold.model.module.adoption.ticket.preview.preview import CarryPreview
from hscaffold.model.module.adoption.ticket.report.report import CarryReport


class CarryView:
    """The terminal preview of the carry-over, in the shape of S-F3-01 (UC-F2-10).

    Attributes:
        TITLE (ClassVar[str]): The title of the preview, which names the other harness.
        COUNT_LINE (ClassVar[str]): The count of the open tickets and of those to carry over.
        TICKET_LINE (ClassVar[str]): The line of a ticket: its stage before and after, then its next command.
        CHECK_LINE (ClassVar[str]): The line of the card and the pull request of a ticket.
        NOT_CHECKED (ClassVar[str]): The word of what was not checked.
        UNMATCHED_LINE (ClassVar[str]): The line of a ticket without exactly one card.
        LIVE_LINE (ClassVar[str]): The line of a live run.
        NOTHING_LINE (ClassVar[str]): The line of a carry-over with nothing to carry.
        REPORT_LINE (ClassVar[str]): The line of a finished carry-over.
        NOT_CARRIED_STAGES (ClassVar[Tuple[CarryStage, ...]]): The stages with nothing to carry over.
        UNMATCHED_CARDS (ClassVar[Dict[CardCheck, str]]): The words for each card count left to the person.
        console (TerminalConsole): The console everything is written through.
        logger (Logger): The logger of the view.

    Notes:
        - The view asks nothing and writes no file (BR-F3-08).
        - The icons of the lines come from ``Theme``, which alone owns them.
        - Indented and aligned lines go through ``console.write``, since wrapping would collapse their spaces.
    """

    TITLE: ClassVar[str] = Theme.COMMAND_ICONS["upgrade"] + " hscaffold adopt --tickets  ·  from the {source} harness"
    COUNT_LINE: ClassVar[str] = "  {count} open tickets ({carry} to carry over)"
    TICKET_LINE: ClassVar[str] = "  {ticket:<8} {before:<20} -> {after:<20} {next_command}"
    CHECK_LINE: ClassVar[str] = "      card: {card}  pull request: {pull_request}"
    NOT_CHECKED: ClassVar[str] = "not checked"
    UNMATCHED_LINE: ClassVar[str] = (
        "  " + Theme.ICONS[LineKind.WARNING] + " {ticket} has {card} card: decide which one it is."
        " No card is created or closed."
    )
    LIVE_LINE: ClassVar[str] = (
        "  " + Theme.ICONS[LineKind.WARNING] + " live run {run} of {ticket}: wait for it to end, or stop it."
    )
    NOTHING_LINE: ClassVar[str] = (
        "Nothing to carry over: every open ticket is carried over already or has nothing to carry."
    )
    REPORT_LINE: ClassVar[str] = (
        "Carried {carried} tickets over in {seconds:.1f} s ({skipped} left as they were). Backups: {backup_folder}"
    )
    NOT_CARRIED_STAGES: ClassVar[Tuple[CarryStage, ...]] = (CarryStage.NOT_PLANNED, CarryStage.PULL_REQUEST)
    UNMATCHED_CARDS: ClassVar[Dict[CardCheck, str]] = {CardCheck.MISSING: "no", CardCheck.SEVERAL: "more than one"}

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the view.

        Args:
            console (TerminalConsole): The console to write through.
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _show_ticket(self, ticket: CarriedTicket, preview: CarryPreview) -> None:
        """Write the line of a ticket, then the line of its card and pull request.

        Args:
            ticket (CarriedTicket): The ticket.
            preview (CarryPreview): The preview, which says what was checked.
        """
        stage = ticket.stage.value
        self.console.write(
            self.TICKET_LINE.format(ticket=ticket.ticket, before=stage, after=stage, next_command=ticket.next_command)
        )
        card = ticket.card.value if preview.cards_checked else self.NOT_CHECKED
        pull_request = (ticket.pull_request or "none") if preview.pull_requests_checked else self.NOT_CHECKED
        self.console.write(self.CHECK_LINE.format(card=card, pull_request=pull_request))
        self.logger.debug("Showed ticket %s at stage %s.", ticket.ticket, stage)

    ############################
    # Publicly Exposed Methods #
    ############################

    def show_preview(self, source: CarrySource, preview: CarryPreview) -> None:
        """Write the preview: the title, the count, each ticket, the live runs and the unmatched cards.

        Args:
            source (CarrySource): The harness the tickets come from.
            preview (CarryPreview): What the carry-over would do.
        """
        carry = sum(
            1 for ticket in preview.tickets if ticket.stage not in self.NOT_CARRIED_STAGES and not ticket.carried
        )
        self.console.write(self.TITLE.format(source=source.value))
        self.console.write("")
        self.console.write(self.COUNT_LINE.format(count=len(preview.tickets), carry=carry))
        for ticket in preview.tickets:
            self._show_ticket(ticket, preview)
        self.show_live(preview.live_runs)
        self.show_unmatched(preview)
        self.logger.info("Showed the preview of %d open tickets, %d to carry over.", len(preview.tickets), carry)

    def show_live(self, runs: List[LiveRun]) -> None:
        """Write one line per live run.

        Args:
            runs (List[LiveRun]): The live runs.
        """
        for run in runs:
            self.console.write(self.LIVE_LINE.format(run=run.run, ticket=run.ticket))
        self.logger.info("Showed %d live runs.", len(runs))

    def show_unmatched(self, preview: CarryPreview) -> None:
        """Write one line per ticket without exactly one card, when the cards were checked.

        Args:
            preview (CarryPreview): What the carry-over would do.
        """
        if not preview.cards_checked:
            self.logger.debug("The cards were not checked, so none is unmatched.")
            return
        unmatched = [ticket for ticket in preview.tickets if ticket.card in self.UNMATCHED_CARDS]
        for ticket in unmatched:
            self.console.write(self.UNMATCHED_LINE.format(ticket=ticket.ticket, card=self.UNMATCHED_CARDS[ticket.card]))
        self.logger.info("Showed %d tickets without exactly one card.", len(unmatched))

    def show_nothing(self) -> None:
        """Write that there is nothing to carry over."""
        self.console.text(self.NOTHING_LINE)
        self.logger.info("Showed that there is nothing to carry over.")

    def show_report(self, report: CarryReport) -> None:
        """Write what the carry-over did, its duration and where the backups are.

        Args:
            report (CarryReport): The report.
        """
        self.console.text(
            self.REPORT_LINE.format(
                carried=len(report.carried),
                seconds=report.duration_ms / 1000,
                skipped=len(report.skipped),
                backup_folder=report.backup_folder or "none",
            )
        )
        self.logger.info("Showed the report of %d carried tickets.", len(report.carried))
