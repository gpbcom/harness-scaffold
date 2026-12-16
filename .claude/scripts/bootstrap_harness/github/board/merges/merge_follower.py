from __future__ import annotations

# Standard library imports
import subprocess
import sys
from datetime import UTC, datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.commands.harness_command import HarnessCommand
from bootstrap_harness.github.board.board_config import BoardConfig
from bootstrap_harness.github.board.state.board_state import BoardState
from bootstrap_harness.reports.gantt.roadmap.ticket_text import TicketText
from bootstrap_harness.tickets.group.done_tickets import DoneTickets


class MergeFollower:
    """Starts ``board.py sync`` once a ticket is merged and the board does not know it yet (TKT-17, L-93).

    Attributes:
        SYNC_SCRIPT (Path): The command file of ``board.py``, of the checkout this class belongs to.
        LOG_FILE (str): The log of the syncs it starts, in the local cache folder of the board.
        NAMED_MAX (int): The most tickets its line names.
        done (DoneTickets): The definition of done.
        text (TicketText): Sorts the ticket IDs.
        logger (Logger): Logger instance.

    Notes:
        - A pull request is merged on GitHub by ``automerge.yml``, whose token cannot write on a project that belongs
          to a user, so the board is synced from here: ``tickets.py watch`` calls it at each report, and
          ``tickets.py sync``, which every session start runs, calls it for what was merged with no watch running.
        - **A sync is due while a done ticket is missing from the last complete sync** (``BoardState.placed``): one
          that GitHub cut off half-way is started again at the next call, and once the board is up to date a call
          starts nothing (TKT-23).
        - **It never holds its caller**: GitHub may make a sync wait for minutes, so it runs detached, its output
          appended to ``<git common dir>/erp/board-sync.log``. ``BoardLock`` keeps two syncs from writing at once.
        - It does nothing for another repository than the board's own, nor before ``board.py bootstrap`` has made the
          project.
    """

    SYNC_SCRIPT: ClassVar[Path] = HarnessCommand.REPOSITORY / ".claude" / "scripts" / "github" / "board.py"
    LOG_FILE: ClassVar[str] = "board-sync.log"
    NAMED_MAX: ClassVar[int] = 5

    def __init__(self, done: Optional[DoneTickets] = None, logger: Optional[Logger] = None) -> None:
        """Create the follower.

        Args:
            done (Optional[DoneTickets]): The definition of done. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.done = done if done else DoneTickets()
        self.text = TicketText()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _start(self, config: BoardConfig) -> None:
        """Start ``board.py sync`` detached from the caller, its output in the log of the board's syncs.

        Args:
            config (BoardConfig): Where the board lives.
        """
        log = config.cache_dir / self.LOG_FILE
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open("a", encoding="utf-8") as output:
            output.write(f"\n=== {datetime.now(UTC).isoformat(timespec='seconds')} a merge: board sync\n")
            output.flush()
            subprocess.Popen(
                [sys.executable, str(self.SYNC_SCRIPT), "sync"],
                cwd=config.main,
                stdin=subprocess.DEVNULL,
                stdout=output,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
        self.logger.info("Started board.py sync in %s, its output in %s.", config.main, log)

    def _line(self, missing: List[str]) -> str:
        """Return the line that says which merges the sync follows.

        Args:
            missing (List[str]): The done tickets the board does not know yet, in order.

        Returns:
            str: The line, which names ``NAMED_MAX`` tickets at most.
        """
        named = ", ".join(missing[-self.NAMED_MAX :])
        more = len(missing) - self.NAMED_MAX
        self.logger.debug("Naming the last of %d tickets.", len(missing))
        return f"📌 Board: syncing the cards after the merge of {named}{f' and {more} more' if more > 0 else ''}"

    ############################
    # Publicly Exposed Methods #
    ############################

    def missing(self, main: Path) -> List[str]:
        """Return the done tickets that the last complete sync of the board did not place.

        Args:
            main (Path): The main checkout.

        Returns:
            List[str]: The ticket IDs in order, empty when the board is up to date or is not this repository's.
        """
        config = BoardConfig()
        if config.main.resolve() != main.resolve():
            self.logger.debug("%s is not the repository of the board: no sync.", main)
            return []
        state = BoardState(config)
        if not state.has_project():
            self.logger.debug("The board has no project yet: no sync.")
            return []
        return sorted(set(self.done.done_tickets(main)) - set(state.placed), key=self.text.key)

    def follow(self, main: Path) -> Optional[str]:
        """Start a sync of the board when a merged ticket is missing from it.

        Args:
            main (Path): The main checkout.

        Returns:
            Optional[str]: The line for the person, or None when the board is up to date.

        Notes:
            The broad ``except`` is deliberate: neither the progress report nor the sync of the branches may fail
            because of the board, so the failure is logged and told in the line instead.
        """
        try:
            missing = self.missing(main)
            if not missing:
                self.logger.debug("The board holds every merged ticket.")
                return None
            self._start(BoardConfig())
            return self._line(missing)
        except Exception as error:
            self.logger.warning("The board sync could not start: %s.", type(error).__name__)
            return f"⚠️ Board: the sync after a merge could not start ({type(error).__name__})"
