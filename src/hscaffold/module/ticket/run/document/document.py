from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.engine.orchestrator.run.graph.task.task import PlanTask
from hscaffold.module.ticket.run.exception import SETicketRunDocumentClaimed


class TicketDocumentGuard:
    """Keeps a ticket's own documents from a task whose plan entry does not list them (REQ-T06-30 criterion 6).

    Attributes:
        DOCUMENTS (ClassVar[Tuple[str, ...]]): The names of the ticket's own documents, sorted.
        TICKETS_FOLDER (ClassVar[str]): The folder of the tickets, from the project root.
        ticket_id (str): The ID of the ticket.
        folder (str): The POSIX path of the ticket's folder from the project root, with no trailing ``/``.
        logger (Logger): The logger of the guard.

    Notes:
        - Paths are compared as POSIX strings and no file is read, so that the result is the same on every platform.
    """

    DOCUMENTS: ClassVar[Tuple[str, ...]] = (
        "EXPLAIN.md",
        "IMPLEMENTATION.md",
        "PLAN.md",
        "PROGRESS.md",
        "REVIEW.md",
        "TICKET.md",
    )
    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"

    def __init__(self, ticket_id: str, folder: Optional[str] = None, logger: Optional[Logger] = None) -> None:
        """Create the guard of one ticket.

        Args:
            ticket_id (str): The ID of the ticket.
            folder (Optional[str]): The POSIX path of the ticket's folder from the project root, the folder named
                after the ticket in ``TICKETS_FOLDER`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.ticket_id = ticket_id
        self.folder = (f"{self.TICKETS_FOLDER}/{ticket_id}" if folder is None else folder).rstrip("/")
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _normalised(self, path: str) -> str:
        """Remove the leading ``./`` and the trailing ``/`` of a path.

        Args:
            path (str): The path.

        Returns:
            str: The path without them.
        """
        return path.removeprefix("./").rstrip("/")

    def _above(self, path: str) -> bool:
        """Say whether a normalised path is a folder at or above the ticket's folder.

        Args:
            path (str): The normalised path.

        Returns:
            bool: ``True`` when it holds every document of the ticket, the project root included.
        """
        return path in ("", ".") or self.folder == path or self.folder.startswith(f"{path}/")

    ############################
    # Publicly Exposed Methods #
    ############################

    def documents(self) -> List[str]:
        """List the ticket's own documents.

        Returns:
            List[str]: The path of each name of ``DOCUMENTS`` in the ticket's folder, in that order.
        """
        return [f"{self.folder}/{name}" for name in self.DOCUMENTS]

    def claimed(self, task: PlanTask, paths: Sequence[str]) -> List[str]:
        """List the documents that paths would give to a task whose plan entry does not list them.

        Args:
            task (PlanTask): The task of the plan.
            paths (Sequence[str]): The files or folders the task would be given.

        Returns:
            List[str]: The documents, in the order of ``documents`` and once each, that ``task.files`` does not
                list exactly.
        """
        given = [self._normalised(path) for path in paths]
        whole = any(self._above(path) for path in given)
        claimed = [name for name in self.documents() if (whole or name in given) and name not in task.files]
        self.logger.debug("Found %d documents of %s claimed by %s.", len(claimed), self.ticket_id, task.id)
        return claimed

    def check(self, task: PlanTask, paths: Sequence[str]) -> None:
        """Refuse paths that would give a task a document its plan entry does not list.

        Args:
            task (PlanTask): The task of the plan.
            paths (Sequence[str]): The files or folders the task would be given.

        Raises:
            SETicketRunDocumentClaimed: When a document of the ticket would be given to the task.
        """
        claimed = self.claimed(task, paths)
        if claimed:
            self.logger.error("The task %s would be given %s, which its plan entry does not list.", task.id, claimed[0])
            raise SETicketRunDocumentClaimed(
                f"The task {task.id} would be given {claimed[0]}, a document of the ticket its plan entry does not list.",  # noqa: E501
                "Change the plan so that no task is given a document of the ticket, then approve it again.",
            )
        self.logger.debug("The paths of %s give no document of %s.", task.id, self.ticket_id)
