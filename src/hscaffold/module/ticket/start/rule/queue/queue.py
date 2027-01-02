from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.ticket.progress.progress import TicketProgressFile


class StartQueueLog:
    """The queue of the approved tickets, as events of each ticket's ``PROGRESS.md`` (REQ-T06-33, BR-F5-08).

    Attributes:
        REFUSED_EVENT (ClassVar[str]): The event of one reason the start rule holds a ticket.
        STARTED_EVENT (ClassVar[str]): The event of the start of a ticket's first build run.
        TICKETS_FOLDER (ClassVar[str]): The folder of the tickets, from the root.
        root (Path): The main checkout.
        logger (Logger): The logger of the class.

    Notes:
        - **The same reason, and the start, are written once**, so a command run again changes no byte (REQ-T01-03).
        - A reason is distinct by its exact text, a line break counting as the space it is written as.
        - **No event text is logged**, only counts.
    """

    REFUSED_EVENT: ClassVar[str] = "Held by the start rule: {reason}"
    STARTED_EVENT: ClassVar[str] = "Build run started"
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"

    def __init__(self, root: Path, logger: Optional[Logger] = None) -> None:
        """Create the log.

        Args:
            root (Path): The main checkout.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _progress(self, ticket_id: str) -> TicketProgressFile:
        """Give the progress file of one ticket.

        Args:
            ticket_id (str): The ticket.

        Returns:
            TicketProgressFile: Its ``PROGRESS.md``.
        """
        return TicketProgressFile(self.root / self.TICKETS_FOLDER / ticket_id)

    ############################
    # Publicly Exposed Methods #
    ############################

    def recorded(self, ticket_id: str) -> List[str]:
        """Read the reasons already recorded for one ticket.

        Args:
            ticket_id (str): The ticket.

        Returns:
            List[str]: The reasons, oldest first, each once, empty when the file is absent.
        """
        prefix = self.REFUSED_EVENT.format(reason="")
        events = self._progress(ticket_id).events()
        reasons = list(dict.fromkeys(event[len(prefix) :] for event in events if event.startswith(prefix)))
        self.logger.debug("Read %d recorded reasons of %s.", len(reasons), ticket_id)
        return reasons

    def record_refusal(self, verdict: StartVerdict, approved: bool) -> List[str]:
        """Record each new reason that holds an approved ticket.

        Args:
            verdict (StartVerdict): The verdict of the start rule.
            approved (bool): Whether the plan of the ticket is approved.

        Returns:
            List[str]: The reasons written, in the order of the verdict, empty when nothing is written.
        """
        if verdict.state is not StartState.HELD or not approved:
            self.logger.debug("No refusal of %s to record.", verdict.ticket)
            return []
        known = set(self.recorded(verdict.ticket))
        fresh: List[str] = []
        for reason in verdict.reasons:
            line = " ".join(reason.splitlines())
            if line not in known:
                known.add(line)
                fresh.append(reason)
        if not fresh:
            self.logger.debug("No new reason holds %s.", verdict.ticket)
            return []
        progress = self._progress(verdict.ticket)
        progress.create()
        for reason in fresh:
            progress.add_event(self.REFUSED_EVENT.format(reason=reason))
        self.logger.info("Recorded %d reasons that hold %s.", len(fresh), verdict.ticket)
        return fresh

    def record_start(self, ticket_id: str) -> None:
        """Record the start of the first build run of one ticket, stamped now.

        Args:
            ticket_id (str): The ticket.
        """
        progress = self._progress(ticket_id)
        if self.STARTED_EVENT in progress.events():
            self.logger.debug("The start of %s is recorded already.", ticket_id)
            return
        progress.create()
        progress.add_event(self.STARTED_EVENT)
        self.logger.info("Recorded the start of the build run of %s.", ticket_id)
