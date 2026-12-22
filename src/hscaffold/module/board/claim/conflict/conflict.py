from __future__ import annotations

# Standard library imports
from datetime import datetime
from logging import Logger, getLogger
from typing import ClassVar, Dict, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.module.board.claim.conflict.conflict import ClaimConflict


class ClaimConflictScreen:
    """Print the claim conflict screen, S-F9-02.

    Attributes:
        UNKNOWN (ClassVar[str]): What is printed for a value that cannot be read.
        UNITS (ClassVar[Tuple[Tuple[str, int], ...]]): The units of an age, from the largest, in seconds.
        console (TerminalConsole): The console that prints, plain under ``NO_COLOR`` or without a TTY.
        logger (Logger): Logger instance.

    Notes:
        - No email is printed.
        - Every detail is on its own line, so the output is the same on a narrow terminal.
    """

    UNKNOWN: ClassVar[str] = "unknown"
    UNITS: ClassVar[Tuple[Tuple[str, int], ...]] = (
        ("day", 86400),
        ("hour", 3600),
        ("minute", 60),
    )

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the screen.

        Args:
            console (Optional[TerminalConsole]): The console, a default one when ``None``.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _age(self, moment: Optional[datetime], now: datetime) -> str:
        """Write how long ago a moment was.

        Args:
            moment (Optional[datetime]): The moment, ``None`` when unknown.
            now (datetime): The current time.

        Returns:
            str: Such as ``2 days ago``, ``just now``, or ``unknown``.
        """
        if moment is None:
            return self.UNKNOWN
        self.logger.debug("Wrote an age.")
        seconds = max(0, int((now - moment).total_seconds()))
        for name, size in self.UNITS:
            if seconds >= size:
                count = seconds // size
                return f"{count} {name}{'' if count == 1 else 's'} ago"
        return "just now"

    def _facts(self, conflict: ClaimConflict, now: datetime) -> Dict[str, str]:
        """Collect the values of the detail lines.

        Args:
            conflict (ClaimConflict): The conflict.
            now (datetime): The current time.

        Returns:
            Dict[str, str]: The text of each detail, by label.
        """
        self.logger.debug("Collected the details of %s.", conflict.ticket)
        release = (
            f"the claim is released after {conflict.idle_days} days with no activity"
            if conflict.idle_days
            else "the claim is never released by time"
        )
        return {
            "State": conflict.state or self.UNKNOWN,
            "Pull request": conflict.pull_request or self.UNKNOWN,
            "Last activity": self._age(conflict.last_activity_at, now),
            "Release": release,
        }

    ############################
    # Publicly Exposed Methods #
    ############################

    def show(self, conflict: ClaimConflict, now: datetime) -> ExitCode:
        """Print the screen.

        Args:
            conflict (ClaimConflict): What to show.
            now (datetime): The current time.

        Returns:
            ExitCode: ``ExitCode.FAILURE``, as the claim was refused.
        """
        ticket = conflict.ticket
        self.console.line(LineKind.REFUSED, f"Claim refused  {ticket} {conflict.title}")
        if conflict.holder_id is None:
            holder = f"{conflict.holder_account}, who is in no person of team.people"
            self.console.text(f"{ticket} is claimed by {holder}.")
        else:
            since = self._age(conflict.since, now)
            self.console.text(f"{ticket} is claimed by {conflict.holder_id} ({conflict.holder_name}), since {since}.")
        for label, value in self._facts(conflict, now).items():
            self.console.text(f"  {label}: {value}")
        ready = ", ".join(conflict.ready) if conflict.ready else "none"
        self.console.line(LineKind.NEXT_STEP, "You can")
        self.console.text(f"  1  take another ticket. Ready now: {ready}")
        self.console.text(
            f"  2  ask {conflict.holder_name} to hand it over: hscaffold claim handover {ticket} --to <you>"
        )
        if conflict.can_take_over:
            self.console.text(f"  3  take it over (lead only): hscaffold claim take {ticket} --take-over")
        self.console.line(LineKind.REFUSED, "Refused: claim conflict. Nothing was changed.")
        self.logger.info("Showed the claim conflict of %s.", ticket)
        return ExitCode.FAILURE
