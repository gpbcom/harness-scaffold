from __future__ import annotations

# Standard library imports
from datetime import UTC, datetime, timedelta
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.claim.record.record import ClaimRecord


class IdleClaim:
    """Decide whether a claim has been left idle (BR-F9-07).

    Attributes:
        PROGRESS_FILE (ClassVar[str]): The path of a ticket's progress file, below the project root.
        root (Path): The root of the project.
        idle_days (int): The days with no activity after which a claim is idle, 0 for never.
        logger (Logger): Logger instance.

    Notes:
        - It reads only the record and the modification time of ``PROGRESS.md``, and starts no process.
    """

    PROGRESS_FILE: ClassVar[str] = "docs/tickets/{ticket}/PROGRESS.md"

    def __init__(self, root: Path, idle_days: int, logger: Optional[Logger] = None) -> None:
        """Create the rule.

        Args:
            root (Path): The root of the project.
            idle_days (int): The days with no activity after which a claim is idle, 0 for never.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.root = root
        self.idle_days = idle_days
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def last_activity(self, record: ClaimRecord) -> datetime:
        """Return the newest sign of activity of a claim.

        Args:
            record (ClaimRecord): The claim.

        Returns:
            datetime: The newer of the record's last activity and the modification time of ``PROGRESS.md``, in UTC.
        """
        moment = record.last_activity_at
        path = self.root / self.PROGRESS_FILE.format(ticket=record.ticket)
        if path.is_file():
            modified = datetime.fromtimestamp(path.stat().st_mtime, tz=UTC)
            self.logger.debug("Progress file of %s modified at %s.", record.ticket, modified)
            moment = max(moment, modified)
        return moment

    def is_idle(self, record: ClaimRecord, item: BoardItem, now: datetime) -> bool:
        """Tell whether a claim is idle.

        Args:
            record (ClaimRecord): The claim.
            item (BoardItem): The board item of the ticket.
            now (datetime): The current time.

        Returns:
            bool: ``False`` when idle days is 0, the item has a pull request or is in review, else whether the last
                activity is more than ``idle_days`` days old.
        """
        if self.idle_days == 0 or item.pull_request or item.column == TicketState.IN_REVIEW:
            self.logger.debug("Claim of %s is exempt from the idle rule.", record.ticket)
            return False
        idle = now - self.last_activity(record) > timedelta(days=self.idle_days)
        self.logger.debug("Claim of %s is idle: %s.", record.ticket, idle)
        return idle
