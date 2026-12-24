from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.engine.orchestrator.run.journal.exception import SEJournalUnreadable
from hscaffold.engine.orchestrator.run.journal.journal import JournalRecorder
from hscaffold.model.engine.orchestrator.run.journal.enums import JournalTaskState
from hscaffold.model.module.rule.status.count.count import TicketStateCount
from hscaffold.module.rule.status.board.board import BoardCountFile


class StatusLine:
    """The status line: the branch, the tickets running and the board's counts, on one line (REQ-T13-06).

    Attributes:
        SEPARATOR (ClassVar[str]): What joins the three segments.
        ICON_COMMANDS (ClassVar[Tuple[str, str, str]]): The commands whose theme icons head the three segments.
        ACTIVE_STATES (ClassVar[Tuple[JournalTaskState, JournalTaskState]]): The task states of a running ticket.
        console (TerminalConsole): The console the line is written through.
        logger (Logger): The logger of the line.

    Notes:
        - The state is local: Git and the files of the Git common folder, never the network.
        - **The line never fails**: each failure is a WARNING and a word on the line.
        - The standard input is not read.
    """

    SEPARATOR: ClassVar[str] = "  "
    ICON_COMMANDS: ClassVar[Tuple[str, str, str]] = ("rule", "ticket", "board")
    ACTIVE_STATES: ClassVar[Tuple[JournalTaskState, JournalTaskState]] = (
        JournalTaskState.RUNNING,
        JournalTaskState.HANDED_OFF,
    )

    def __init__(self, console: Optional[TerminalConsole] = None, logger: Optional[Logger] = None) -> None:
        """Create the status line.

        Args:
            console (Optional[TerminalConsole]): The console, a default one when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _is_running(self, git_dir: Path, ticket: str) -> bool:
        """Tell whether a ticket has a task running or handed off.

        Args:
            git_dir (Path): The Git common folder.
            ticket (str): The ticket.

        Returns:
            bool: ``True`` when its journal has such a task, ``False`` when it has none or cannot be read.
        """
        try:
            journal = JournalRecorder(git_dir, ticket).journal()
        except SEJournalUnreadable as error:
            self.logger.warning("Skipped the journal of %s: %s.", ticket, type(error).__name__)
            return False
        if journal is None:
            return False
        return any(task.state in self.ACTIVE_STATES for task in journal.tasks)

    def _running(self, git_dir: Path) -> List[str]:
        """List the tickets that are running.

        Args:
            git_dir (Path): The Git common folder.

        Returns:
            List[str]: The ticket ids, sorted.
        """
        folder = git_dir / JournalRecorder.FOLDER_NAME
        try:
            names = sorted(path.name for path in folder.iterdir() if path.is_dir())
        except OSError as error:
            self.logger.debug("No journals in %s: %s.", folder, type(error).__name__)
            return []
        running = [name for name in names if self._is_running(git_dir, name)]
        self.logger.debug("Found %d running tickets of %d journals.", len(running), len(names))
        return running

    def _board(self, git_dir: Path) -> str:
        """Draw the board segment.

        Args:
            git_dir (Path): The Git common folder.

        Returns:
            str: The segment, without its icon.
        """
        counts = BoardCountFile(git_dir).counts()
        self.logger.debug("Board counts known: %s.", counts is not None)
        if counts is None:
            return "board unknown"
        shown = self._shown(counts)
        return f"board {', '.join(shown)}" if shown else "board empty"

    def _shown(self, counts: List[TicketStateCount]) -> List[str]:
        """List the non-zero counts as words.

        Args:
            counts (List[TicketStateCount]): The count of each state.

        Returns:
            List[str]: The ``<state> <count>`` words, in the order of the counts.
        """
        shown = [f"{item.state.value} {item.count}" for item in counts if item.count]
        self.logger.debug("Shown %d of %d states.", len(shown), len(counts))
        return shown

    def _segments(self, branch: str, git_dir: Optional[Path]) -> List[str]:
        """Draw the three segments.

        Args:
            branch (str): The branch segment's name word.
            git_dir (Optional[Path]): The Git common folder, ``None`` outside Git.

        Returns:
            List[str]: The branch, tickets and board segments, without icons.
        """
        self.logger.debug("Drawing the segments of branch %s.", branch)
        running = self._running(git_dir) if git_dir is not None else []
        board = self._board(git_dir) if git_dir is not None else "board unknown"
        tickets = f"running {', '.join(running)}" if running else "running none"
        return [f"branch {branch}", tickets, board]

    def _decorate(self, segments: List[str]) -> str:
        """Join the segments, each with its icon unless the output is plain.

        Args:
            segments (List[str]): The three segments.

        Returns:
            str: The line.
        """
        self.logger.debug("Decorating %d segments.", len(segments))
        if self.console.probe.is_plain():
            return self.SEPARATOR.join(segments)
        icons = [self.console.theme.command_icon(command) for command in self.ICON_COMMANDS]
        return self.SEPARATOR.join(f"{icon} {segment}" for icon, segment in zip(icons, segments, strict=True))

    async def _git_state(self, cwd: Path) -> Tuple[str, Optional[Path]]:
        """Ask Git for the branch and the common folder.

        Args:
            cwd (Path): The folder Git runs in.

        Returns:
            Tuple[str, Optional[Path]]: The branch name, ``detached`` or ``none``, and the Git common folder, which
            is ``None`` when Git fails.
        """
        git = GitProcess()
        try:
            common = (await git.call(["rev-parse", "--git-common-dir"], cwd)).strip()
        except (SEGitError, OSError) as error:
            self.logger.warning("Git cannot tell the repository of %s: %s.", cwd, type(error).__name__)
            return "none", None
        git_dir = cwd / common if common else None
        try:
            branch = (await git.call(["symbolic-ref", "--short", "HEAD"], cwd)).strip()
        except (SEGitError, OSError) as error:
            self.logger.debug("No branch in %s: %s.", cwd, type(error).__name__)
            return "detached", git_dir
        return (branch or "detached"), git_dir

    ############################
    # Publicly Exposed Methods #
    ############################

    def draw(self, cwd: Path) -> ExitCode:
        """Write the status line.

        Args:
            cwd (Path): The folder the line is drawn for.

        Returns:
            ExitCode: ``SUCCESS``, always.
        """
        branch, git_dir = asyncio.run(self._git_state(cwd))
        line = self._decorate(self._segments(branch, git_dir))
        self.console.write(line)
        self.logger.info("Drew the status line for %s.", cwd)
        return ExitCode.SUCCESS
