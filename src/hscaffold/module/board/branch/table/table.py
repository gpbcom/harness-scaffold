from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.model.module.board.branch.enums import BranchAction, BranchLocation
from hscaffold.model.module.board.branch.verdict.verdict import BranchVerdict


class BranchTable:
    """Print the table of verdicts, one row per branch (UC-F6-05).

    Attributes:
        HEADERS (ClassVar[Tuple[str, str]]): The two column headers.
        EMPTY (ClassVar[str]): The text printed when there is no branch.
        console (TerminalConsole): The console the table is printed through.
        logger (Logger): The logger of the table.

    Notes:
        - The console falls back to ``name: value`` lines in plain mode.
        - A worktree path is written with ``/`` on every system.
    """

    HEADERS: ClassVar[Tuple[str, str]] = ("Branch", "Verdict")
    EMPTY: ClassVar[str] = "There is no branch to judge."

    def __init__(self, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the table.

        Args:
            console (TerminalConsole): The console to print through.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _place(self, location: BranchLocation) -> str:
        """Write where a branch exists.

        Args:
            location (BranchLocation): The location.

        Returns:
            str: The place.
        """
        match location:
            case BranchLocation.LOCAL:
                return "local"
            case BranchLocation.REMOTE:
                return "on the host"
            case BranchLocation.BOTH:
                return "local and on the host"

    def _happens(self, action: BranchAction) -> str:
        """Write what prune does to a branch.

        Args:
            action (BranchAction): The action.

        Returns:
            str: What happens.
        """
        match action:
            case BranchAction.NONE:
                return "left alone"
            case BranchAction.REBASE:
                return "rebased by prune --rebase-live"
            case BranchAction.DELETE:
                return "deleted by prune after a backup"

    ############################
    # Publicly Exposed Methods #
    ############################

    def describe(self, verdict: BranchVerdict) -> str:
        """Describe a verdict in one line.

        Args:
            verdict (BranchVerdict): The verdict.

        Returns:
            str: The verdict, its reason, its place and what happens, then its worktree and ticket if set.
        """
        parts = [
            f"{verdict.verdict.value} ({verdict.reason.value})",
            self._place(verdict.location),
            self._happens(verdict.action),
        ]
        if verdict.worktree is not None:
            parts.append(f"worktree {verdict.worktree.as_posix()}")
        if verdict.ticket:
            parts.append(f"ticket {verdict.ticket}")
        self.logger.debug("Described the branch %s.", verdict.branch)
        return ", ".join(parts)

    def show(self, verdicts: List[BranchVerdict]) -> None:
        """Print the table, or the empty text when there is no verdict.

        Args:
            verdicts (List[BranchVerdict]): The verdicts, in the order to print.
        """
        if not verdicts:
            self.logger.debug("There is no verdict to print.")
            self.console.line(LineKind.INFORMATION, self.EMPTY)
            return
        rows = [(verdict.branch, self.describe(verdict)) for verdict in verdicts]
        self.console.table(rows, self.HEADERS)
        self.logger.info("Printed %d verdicts.", len(rows))
