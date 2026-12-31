from __future__ import annotations

# Standard library imports
from collections import Counter
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.board.watch.enums import CommentOutcome, RoundGate
from hscaffold.model.module.board.watch.table.table import WatchTable
from hscaffold.model.module.board.watch.watch import PullRequestWatch


class WatchTablePrinter:
    """Print the table of the watched pull requests (UC-F6-08, step 9).

    Attributes:
        NO_TICKET (ClassVar[str]): The text written for a pull request with no ticket.
        HEADER (ClassVar[str]): The first line of the table.
        UNREACHABLE (ClassVar[str]): The line written when the host did not answer.
        console (TerminalConsole): The console the table is printed through.
        logger (Logger): The logger of the printer.

    Notes:
        - No comment body and no title is printed.
        - A character that cannot be printed is written as a space, so that no text of the host adds a line
          or a terminal code.
    """

    NO_TICKET: ClassVar[str] = "-"
    HEADER: ClassVar[str] = "Pull request, ticket, checks, review, merge, comments, round"
    UNREACHABLE: ClassVar[str] = "The host could not be read, so the watches were last read at:"

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the printer.

        Args:
            console (TerminalConsole): The console to print through.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _row(self, watch: PullRequestWatch) -> str:
        """Write the line of one watch.

        Args:
            watch (PullRequestWatch): The watch.

        Returns:
            str: The number, the ticket, the three statuses, the comments by outcome and the gate of the round.
        """
        parts = [
            f"#{watch.number} {watch.ticket or self.NO_TICKET}",
            f"checks {watch.checks.value}",
            f"review {watch.review.value}",
            f"merge {watch.merge.value}",
        ]
        counts = Counter(comment.outcome.value for comment in watch.comments)
        if counts:
            parts.append("comments " + ", ".join(f"{counts[outcome]} {outcome}" for outcome in sorted(counts)))
        if watch.round is not None:
            parts.append(f"round {watch.round.gate.value}")
        self.logger.debug("Wrote the line of the pull request %d.", watch.number)
        return ", ".join(parts)

    def _waits(self, gate: RoundGate) -> bool:
        """Say whether a round at a gate waits for the person.

        Args:
            gate (RoundGate): The gate of the round.

        Returns:
            bool: True at the approval of the plan and at the review of the code.
        """
        match gate:
            case RoundGate.PLAN_APPROVAL | RoundGate.CODE_REVIEW:
                waits = True
            case RoundGate.PUSHING | RoundGate.QA_FLEET | RoundGate.RUNNING | RoundGate.STOPPED:
                waits = False
        self.logger.debug("A round at %s waits for the person: %s.", gate.value, waits)
        return waits

    def _waiting(self, watches: List[PullRequestWatch]) -> List[str]:
        """Write the rounds that wait for the person.

        Args:
            watches (List[PullRequestWatch]): The watches, in the order to print.

        Returns:
            List[str]: One line per waiting round.
        """
        lines = [
            f"#{watch.number} {watch.round.id} waits at {watch.round.gate.value}"
            for watch in watches
            if watch.round is not None and self._waits(watch.round.gate)
        ]
        self.logger.debug("Listed %d waiting rounds.", len(lines))
        return lines

    def _reported(self, watches: List[PullRequestWatch]) -> List[str]:
        """Write the comments reported to the person.

        Args:
            watches (List[PullRequestWatch]): The watches, in the order to print.

        Returns:
            List[str]: One line per reported comment, with its author and reason.
        """
        lines = [
            f"#{watch.number} comment {comment.id} by {comment.author}: {comment.reason}"
            for watch in watches
            for comment in watch.comments
            if comment.outcome is CommentOutcome.REPORTED
        ]
        self.logger.debug("Listed %d reported comments.", len(lines))
        return lines

    def _printable(self, line: str) -> str:
        """Replace the characters of a line that cannot be printed.

        Args:
            line (str): The line.

        Returns:
            str: The line, each such character written as a space.

        Notes:
            - Runs for every event: the number of lines is logged by ``lines``.
        """
        return "".join(character if character.isprintable() else " " for character in line)

    ############################
    # Publicly Exposed Methods #
    ############################

    def lines(self, table: WatchTable) -> List[str]:
        """Write the table as plain lines.

        Args:
            table (WatchTable): The table of the round.

        Returns:
            List[str]: The header, the watches by number, the closed numbers, the waiting rounds, the reported
                comments, the held lines, the set-aside files and, when the host did not answer, the last read times.
        """
        watches = sorted(table.watches, key=lambda watch: watch.number)
        lines = [
            self.HEADER,
            *(self._row(watch) for watch in watches),
            *(f"#{number} merged or closed" for number in table.closed),
            *self._waiting(watches),
            *self._reported(watches),
            *table.held,
            *(f"Set aside: {name}" for name in table.set_aside),
        ]
        if not table.reachable:
            lines.append(self.UNREACHABLE)
            lines.extend(f"#{watch.number} read at {watch.read_at.isoformat()}" for watch in watches)
        self.logger.debug("Wrote a table of %d lines.", len(lines))
        return [self._printable(line) for line in lines]

    def print_table(self, table: WatchTable) -> None:
        """Print the table through the console.

        Args:
            table (WatchTable): The table of the round.
        """
        lines = self.lines(table)
        for line in lines:
            self.console.write(line)
        self.logger.info("Printed the table of %d watches.", len(table.watches))

    def print_json(self, table: WatchTable) -> None:
        """Print the table as JSON, with the keys of the files.

        Args:
            table (WatchTable): The table of the round.
        """
        self.console.write(table.model_dump_json(by_alias=True))
        self.logger.info("Printed %d watches as JSON.", len(table.watches))
