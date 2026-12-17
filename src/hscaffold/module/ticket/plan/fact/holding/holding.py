from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.plan.document.document import TicketPlanFile


class TicketHolding:
    """The files the plans of the other open tickets list (UC-F5-02, step 3).

    Attributes:
        tickets (Path): The folder of the tickets.
        logger (Logger): The logger of the class.

    Notes:
        - It only informs: the start rule that holds a run is not here, and nothing is refused.
        - An open ticket has a ``PLAN.md`` whose push line is not ``APPROVED``.
        - A plan that cannot be read is logged at ``WARNING`` and skipped.
    """

    def __init__(self, tickets: Path, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            tickets (Path): The folder of the tickets.
            logger (Optional[Logger]): The logger of the class.
        """
        self.tickets = tickets
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _files(self, folder: Path) -> Optional[List[str]]:
        """Read the files of one ticket's plan if the ticket is open.

        Args:
            folder (Path): The folder of the ticket.

        Returns:
            Optional[List[str]]: The sorted files, or ``None``
                when the ticket is not open or its plan is unreadable.
        """
        plan = TicketPlanFile(folder)
        if not plan.exists():
            self.logger.debug("No plan in %s.", folder)
            return None
        try:
            if plan.push() == "APPROVED":
                self.logger.debug("The push of %s is approved.", folder.name)
                return None
            tasks = plan.tasks()
        except SETicketPlanUnreadable:
            self.logger.warning("Skipped the unreadable plan of %s.", folder.name)
            return None
        return sorted({path for task in tasks for path in task.files})

    ############################
    # Publicly Exposed Methods #
    ############################

    def held(self, ticket_id: str) -> Dict[str, List[str]]:
        """Give the files each other open ticket lists.

        Args:
            ticket_id (str): The ticket asked about, which is left out.

        Returns:
            Dict[str, List[str]]: Each other open ticket, sorted, with its sorted files.
        """
        held: Dict[str, List[str]] = {}
        if not self.tickets.is_dir():
            self.logger.debug("No tickets folder at %s.", self.tickets)
            return held
        for folder in sorted(self.tickets.iterdir()):
            if folder.name == ticket_id or not folder.is_dir():
                continue
            files = self._files(folder)
            if files is not None:
                held[folder.name] = files
        self.logger.debug("Found %d other open tickets.", len(held))
        return held

    def holders(self, ticket_id: str, files: List[str]) -> List[str]:
        """Name each other open ticket that holds one of the files.

        Args:
            ticket_id (str): The ticket asked about, which is left out.
            files (List[str]): The files to look for.

        Returns:
            List[str]: One ``T1.02 (<file>, <file>)`` per ticket, with its shared files sorted.
        """
        wanted = set(files)
        holders: List[str] = []
        for other, held in self.held(ticket_id).items():
            shared = [path for path in held if path in wanted]
            if shared:
                holders.append(f"{other} ({', '.join(shared)})")
        self.logger.debug("Found %d holders of %d files.", len(holders), len(files))
        return holders
