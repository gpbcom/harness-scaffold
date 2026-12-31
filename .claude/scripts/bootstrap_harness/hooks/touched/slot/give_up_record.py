from __future__ import annotations

# Standard library imports
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.record.wait_log import WaitLog
from bootstrap_harness.reports.progress.events.events_log import EventsLog
from bootstrap_harness.reports.progress.models.events.event_row import EventRow
from bootstrap_harness.reports.progress.progress_paths import ProgressPaths


class SlotGiveUpRecord:
    """The record of a hand-back hook that gave up waiting for a heavy-work slot (TKT-13, TKT-30).

    Attributes:
        EVENT (str): The event written in the ticket's Events table, the wait and the worktree to fill in.
        BY (str): Who the event is by.
        RESULT (str): How it ended.
        LOG (str): The record of the hooks of no known ticket, under the harness's state folder of git's directory.
        repository (CheckRepository): Finds git's common directory.
        logger (Logger): Logger instance.

    Notes:
        - A hook that knows its ticket writes the row ``progress.py event`` writes, in the ticket's ``PROGRESS.md``
          (TKT-10). Without a ticket it appends to ``<git common dir>/erp/waits/hook-slot-waits.jsonl``.
    """

    EVENT: ClassVar[str] = "Hook gave up on a heavy-work slot after {wait:.0f} s in {worktree}"
    BY: ClassVar[str] = "hook"
    RESULT: ClassVar[str] = "⏭️ left to the verifier"
    LOG: ClassVar[str] = "waits/hook-slot-waits.jsonl"

    def __init__(self, repository: Optional[CheckRepository] = None, logger: Optional[Logger] = None) -> None:
        """Create the record.

        Args:
            repository (Optional[CheckRepository]): Finds git's common directory. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.repository = repository if repository else CheckRepository()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def log_path(self, root: Path) -> Optional[Path]:
        """Return the record of the hooks of no known ticket.

        Args:
            root (Path): A checkout or a worktree of the repository.

        Returns:
            Optional[Path]: The file, or None outside a repository.
        """
        common = self.repository.common_dir(root)
        return common / self.repository.STATE_FOLDER / self.LOG if common is not None else None

    def record(self, top: Path, ticket: str, wait_s: float) -> None:
        """Record that a hook gave up, on its ticket when it knows it, else in the record of the collector.

        Args:
            top (Path): The worker's worktree.
            ticket (str): The worker's ticket, or an empty string.
            wait_s (float): How long the hook waited, in seconds.
        """
        if ticket:
            event = self.EVENT.format(wait=wait_s, worktree=top.name)
            folder = ProgressPaths(repository=top).ticket_folder(ticket)
            row = EventRow(time.strftime(EventsLog.EVENT_TIME), event, self.BY, self.RESULT)
            try:
                EventsLog().add_events(ticket, [row], folder / "PROGRESS.md")
            except OSError as error:
                self.logger.warning("The give-up of %s is not recorded: %s.", ticket, type(error).__name__)
            return
        path = self.log_path(top)
        if path is None:
            self.logger.warning("No git common directory for %s: the give-up is not recorded.", top)
            return
        WaitLog(path).append({"at": time.time(), "waited_s": round(wait_s, 1), "worktree": top.name})
        self.logger.info("Recorded the give-up of the hook of %s.", top.name)
