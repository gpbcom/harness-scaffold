from __future__ import annotations

# Standard library imports
import re
import time
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Pattern

# First-party imports
from bootstrap_harness.reports.progress.events.events_log import EventsLog
from bootstrap_harness.reports.progress.models.events.event_row import EventRow


class StartRefusals:
    """Why the start rule held an approved ticket, one event per distinct reason (TKT-16, TKT-23, TKT-30).

    Attributes:
        APPROVED (str): The status line of an approved plan.
        PREFIX (str): The start of each event, before the reason.
        BY (str): Who the events are by.
        RESULT (str): How they ended.
        RUN_IDS (Pattern[str]): The run ids of a live run's sentence, which differ from one run to the next.
        events (EventsLog): Writes the Events table.
        logger (Logger): Logger instance.

    Notes:
        - A reason already in the table is not written again, whatever its time: ``check`` and ``next`` run many times
          on the same ticket (TKT-23).
        - The path of the main checkout is written ``.``, so that no event names a folder of the machine.
    """

    APPROVED: ClassVar[str] = "**Plan:** 🟢 Approved"
    PREFIX: ClassVar[str] = "Start held: "
    BY: ClassVar[str] = "start rule"
    RESULT: ClassVar[str] = "⛔"
    RUN_IDS: ClassVar[Pattern[str]] = re.compile(r" \(wf_[^)]*\)")

    def __init__(self, events: Optional[EventsLog] = None, logger: Optional[Logger] = None) -> None:
        """Create the recorder.

        Args:
            events (Optional[EventsLog]): Writes the Events table. Defaults to a new one.
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.events = events if events else EventsLog()

    ############################
    # Internal Helpers Methods #
    ############################

    def _approved(self, folder: Path) -> bool:
        """Tell whether the plan of a ticket is approved.

        Args:
            folder (Path): The ticket's folder.

        Returns:
            bool: True when ``PLAN.md`` holds the approved status line.
        """
        plan = folder / "PLAN.md"
        if not plan.is_file():
            return False
        return any(line.startswith(self.APPROVED) for line in plan.read_text(encoding="utf-8").splitlines())

    ############################
    # Publicly Exposed Methods #
    ############################

    def record(self, main: Path, home: Path, ticket: str, problems: List[str]) -> List[str]:
        """Write each reason not yet in the ticket's Events table, for an approved ticket.

        Args:
            main (Path): The main checkout.
            home (Path): The checkout that holds the ticket's documents.
            ticket (str): The ticket ID.
            problems (List[str]): Why the start rule holds it.

        Returns:
            List[str]: The lines added, none when the plan is not approved or every reason is there already.
        """
        folder = home / "docs" / "tickets" / ticket
        if not problems or not self._approved(folder):
            self.logger.debug("Nothing to record for %s.", ticket)
            return []
        progress = folder / "PROGRESS.md"
        text = progress.read_text(encoding="utf-8") if progress.is_file() else ""
        now = time.strftime(EventsLog.EVENT_TIME)
        rows: List[EventRow] = []
        for problem in problems:
            reason = self.RUN_IDS.sub("", problem.replace(str(main), "."))
            event = f"{self.PREFIX}{reason}"
            if f"| {self.events.formatter.cell(event)} |" in text:
                continue
            rows.append(EventRow(now, event, self.BY, self.RESULT))
        added = self.events.add_events(ticket, rows, progress) if rows else []
        self.logger.info("Recorded %d reasons the start rule holds %s.", len(added), ticket)
        return added
