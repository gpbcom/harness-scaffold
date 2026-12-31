from __future__ import annotations

# Standard library imports
import json
from datetime import datetime
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from bootstrap_harness.checks.check_repository import CheckRepository
from bootstrap_harness.checks.models.check_entry import CheckEntry
from bootstrap_harness.models.json_types import JsonTypes


class CheckTimesFile:
    """The times of every run of a ticket's code checks, ``docs/tickets/<ID>/tests-evidences/check-times.json``.

    Attributes:
        FILE_NAME (str): The name of the file.
        repository (Path): The root of the checkout the file is written in.
        logger (Logger): Logger instance.

    Notes:
        - ``verdict.json`` holds the last run only: each run clears it, and a reused verdict runs no code check, so the
          time of the earlier rounds would be lost. This file keeps one record per run that waited for a slot, which
          the efficiency collector adds up (TKT-30).
    """

    FILE_NAME: ClassVar[str] = "check-times.json"

    def __init__(self, repository: Optional[Path] = None, logger: Optional[Logger] = None) -> None:
        """Create the file.

        Args:
            repository (Optional[Path]): The root of the checkout. Defaults to the one of this package.
            logger (Optional[Logger]): Logger instance.
        """
        self.repository = repository if repository is not None else CheckRepository.ROOT
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def path(self, ticket: str) -> Path:
        """Return the path of the ticket's file.

        Args:
            ticket (str): The ticket ID.

        Returns:
            Path: ``docs/tickets/<ID>/tests-evidences/check-times.json`` under the repository.
        """
        return self.repository / "docs" / "tickets" / ticket / "tests-evidences" / self.FILE_NAME

    def runs(self, ticket: str) -> List[JsonTypes.Object]:
        """Return the recorded runs of a ticket.

        Args:
            ticket (str): The ticket ID.

        Returns:
            List[JsonTypes.Object]: The runs, oldest first, none when the file is missing or unreadable.
        """
        try:
            document = json.loads(self.path(ticket).read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.logger.debug("No times of checks to read for %s.", ticket)
            return []
        runs = document.get("runs") if isinstance(document, dict) else None
        found = [run for run in runs if isinstance(run, dict)] if isinstance(runs, list) else []
        self.logger.debug("Read %d runs of checks of %s.", len(found), ticket)
        return found

    def append(self, ticket: str, slot_wait_s: float, entries: List[CheckEntry]) -> None:
        """Record the wait for a slot of one run and how long each of its commands ran.

        Args:
            ticket (str): The ticket ID.
            slot_wait_s (float): How long the run waited for its heavy-work slot, in seconds.
            entries (List[CheckEntry]): The checks of the run.
        """
        run: JsonTypes.Object = {
            "at": datetime.now().astimezone().isoformat(timespec="seconds"),
            "slot_wait_s": slot_wait_s,
            "checks": [
                {"name": entry.name, "duration_s": entry.duration_s}
                for entry in entries
                if entry.duration_s is not None
            ],
        }
        document = {"ticket": ticket, "runs": [*self.runs(ticket), run]}
        path = self.path(ticket)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(document, indent=1) + "\n", encoding="utf-8")
        self.logger.info("Recorded the times of a run of the checks of %s.", ticket)
