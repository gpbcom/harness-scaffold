from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime
from functools import partial
from logging import Logger, getLogger
from pathlib import Path
from typing import Callable, ClassVar, Optional

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.module.ticket.flow import TicketFlow
from hscaffold.module.ticket.progress.progress import TicketProgressFile
from hscaffold.module.ticket.timing.exception import (
    SETicketTimingError,
    SETicketTimingReviewNoTicket,
    SETicketTimingReviewNotStarted,
    SETicketTimingReviewRunning,
)


class TicketReviewTimer(TicketFlow):
    """The timer of the code review of the person, kept as events of the ``PROGRESS.md`` of the ticket.

    Attributes:
        STARTED_EVENT (ClassVar[str]): The event of the start of a review.
        ENDED_PREFIX (ClassVar[str]): The start of the event of the end of a review.
        ENDED_EVENT (ClassVar[str]): The event of the end of a review.
        STARTED_TEXT (ClassVar[str]): The text printed when a review starts.
        ENDED_TEXT (ClassVar[str]): The text printed when a review ends.
        USAGE_TEXT (ClassVar[str]): The text printed unless exactly one of the two flags is given.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed through.
        clock (Callable[[], datetime]): Gives the time of now.
        logger (Logger): The logger of the timer.

    Notes:
        - The review needs no network and no Git host.
        - A review is open when its last start is later than the last end.
        - **No ticket text is logged**, only IDs and counts.
    """

    STARTED_EVENT: ClassVar[str] = "Code review started."
    ENDED_PREFIX: ClassVar[str] = "Code review ended"
    ENDED_EVENT: ClassVar[str] = "Code review ended after {duration} ({seconds} s)."
    STARTED_TEXT: ClassVar[str] = "Review timer of {ticket} started."
    ENDED_TEXT: ClassVar[str] = "Review of {ticket} took {duration}."
    USAGE_TEXT: ClassVar[str] = "Give exactly one of --start and --end."

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        clock: Optional[Callable[[], datetime]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the timer.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            clock (Optional[Callable[[], datetime]]): Gives the time of now, the UTC clock when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, console)
        self.clock = clock if clock else partial(datetime.now, UTC)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _progress(self, ticket_id: str) -> TicketProgressFile:
        """Give the progress file of a ticket that has a folder.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            TicketProgressFile: The progress file of the ticket.

        Raises:
            SETicketTimingReviewNoTicket: When the ticket has no folder.
        """
        folder = self.folder(ticket_id)
        if not folder.is_dir():
            self.logger.error("The ticket %s has no folder.", ticket_id)
            raise SETicketTimingReviewNoTicket(
                f"The ticket {ticket_id} has no folder.",
                "Plan the ticket, then time its review.",
            )
        self.logger.debug("Found the folder of %s.", ticket_id)
        return TicketProgressFile(folder)

    def _open_start(self, progress: TicketProgressFile) -> Optional[datetime]:
        """Find the start of the review that is running.

        Args:
            progress (TicketProgressFile): The progress file of the ticket.

        Returns:
            Optional[datetime]: The last start when no end follows it, else ``None``.
        """
        starts = progress.moments(self.STARTED_EVENT)
        ends = progress.moments(self.ENDED_PREFIX)
        if starts and (not ends or starts[-1] > ends[-1]):
            self.logger.debug("A review is open.")
            return starts[-1]
        self.logger.debug("No review is open.")
        return None

    def _duration(self, seconds: int) -> str:
        """Write a duration.

        Args:
            seconds (int): The whole seconds.

        Returns:
            str: The duration as ``HH:MM:SS``, the hours going past 24.
        """
        minutes, rest = divmod(seconds, 60)
        hours, minutes = divmod(minutes, 60)
        self.logger.debug("Writing a duration of %d seconds.", seconds)
        return f"{hours:02d}:{minutes:02d}:{rest:02d}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def begin(self, ticket_id: str) -> None:
        """Start the review of a ticket.

        Args:
            ticket_id (str): The ID of the ticket.

        Raises:
            SETicketTimingReviewRunning: When a review of the ticket is running.

        Notes:
            - A ticket with no folder raises ``SETicketTimingReviewNoTicket``.
        """
        progress = self._progress(ticket_id)
        if self._open_start(progress) is not None:
            self.logger.error("A review of %s is already running.", ticket_id)
            raise SETicketTimingReviewRunning(
                f"A review of {ticket_id} is already running.",
                "End it before you start another one.",
            )
        progress.add_event(self.STARTED_EVENT, self.clock())
        self.logger.info("Started the review of %s.", ticket_id)

    def end(self, ticket_id: str) -> int:
        """End the running review of a ticket.

        Args:
            ticket_id (str): The ID of the ticket.

        Returns:
            int: The whole seconds since the start of the review.

        Raises:
            SETicketTimingReviewNotStarted: When no review of the ticket is running.

        Notes:
            - A ticket with no folder raises ``SETicketTimingReviewNoTicket``.
        """
        progress = self._progress(ticket_id)
        started = self._open_start(progress)
        if started is None:
            self.logger.error("No review of %s is running.", ticket_id)
            raise SETicketTimingReviewNotStarted(
                f"No review of {ticket_id} is running.",
                "Start the review before you end it.",
            )
        now = self.clock()
        seconds = int((now - started).total_seconds())
        progress.add_event(self.ENDED_EVENT.format(duration=self._duration(seconds), seconds=seconds), now)
        self.logger.info("Ended the review of %s after %d seconds.", ticket_id, seconds)
        return seconds

    async def time(self, ticket_id: str, start: bool, end: bool) -> ExitCode:
        """Start or end the review of a ticket, and print what was done.

        Args:
            ticket_id (str): The ID of the ticket, as the person gave it.
            start (bool): Whether to start the review.
            end (bool): Whether to end the review.

        Returns:
            ExitCode: ``USAGE`` unless exactly one flag is set, ``FAILURE`` on a timing error, else ``SUCCESS``.

        Notes:
            - An ID that is not of the form ``T<phase>.<nn>`` raises ``SETicketIdInvalid``.
        """
        if start == end:
            self.console.write(self.USAGE_TEXT)
            self.logger.info("Refused a review without exactly one flag.")
            return ExitCode.USAGE
        identifier = self.ticket_id(ticket_id)
        try:
            if start:
                self.begin(identifier)
                text = self.STARTED_TEXT.format(ticket=identifier)
            else:
                duration = self._duration(self.end(identifier))
                text = self.ENDED_TEXT.format(ticket=identifier, duration=duration)
        except SETicketTimingError as error:
            self.console.write(error.message)
            self.logger.info("The review of %s was not timed: %s.", identifier, type(error).__name__)
            return ExitCode.FAILURE
        self.console.write(text)
        self.logger.info("Timed the review of %s.", identifier)
        return ExitCode.SUCCESS
