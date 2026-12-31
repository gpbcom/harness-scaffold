from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional, Tuple

# First-party imports
from hscaffold.engine.orchestrator.run.graph.exception import SEGraphError
from hscaffold.engine.orchestrator.worktree.worktree import WorktreeFolder
from hscaffold.model.module.rule.hook.owner.owner import FailureOwners
from hscaffold.module.ticket.exception import SETicketPlanUnreadable
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.plan.fact.fact import PlannerFacts


class FailureOwnersReader:
    """The reader of who holds the files a failed check of a worker worktree may name (UC-F7-04).

    Attributes:
        PLAN_FOLDER (ClassVar[Tuple[str, str]]): The folders, below the checkout, that hold the plan of a ticket.
        logger (Logger): The logger of the reader.

    Notes:
        - The plan is read only through ``TicketPlanFile``, the other open tickets through ``PlannerFacts``.
        - **It never raises**: what cannot be read gives ``None``, so that the failure blocks.
    """

    PLAN_FOLDER: ClassVar[Tuple[str, str]] = ("docs", "tickets")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _worktree(self, top: Path) -> Optional[Tuple[Path, str, str]]:
        """Read the checkout, the ticket and the task from a worker worktree's folder.

        Args:
            top (Path): The resolved root of the worktree.

        Returns:
            Optional[Tuple[Path, str, str]]: The main checkout, the ticket and the task, or ``None`` when the folder
            is no worker worktree.
        """
        parent = top.parent
        suffix = WorktreeFolder.SUFFIX
        ticket, separator, task = top.name.rpartition("-")
        if not (parent.name.startswith(".") and parent.name.endswith(suffix) and ticket and separator and task):
            self.logger.debug("The folder is no worker worktree.")
            return None
        self.logger.debug("Found the worktree of task %s of ticket %s.", task, ticket)
        return parent.parent / parent.name[1 : -len(suffix)], ticket, task

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, top: Path) -> Optional[FailureOwners]:
        """Read who holds the files, for the worker of one worktree.

        Args:
            top (Path): The root of the worker worktree.

        Returns:
            Optional[FailureOwners]: The task's files, the other tasks' files and those of the other open tickets, or
            ``None`` when the folder is no worker worktree, or the plan cannot be read or lacks the task.
        """
        found = self._worktree(top.resolve())
        if found is None:
            self.logger.warning("No owners are read: the folder is no worker worktree.")
            return None
        checkout, ticket, task_id = found
        tickets = checkout.joinpath(*self.PLAN_FOLDER)
        try:
            tasks = [task for wave in TicketPlanFile(tickets / ticket).waves() for task in wave]
            open_tickets = PlannerFacts(checkout, tickets).held(ticket)
        except (SETicketPlanUnreadable, SEGraphError, OSError) as error:
            self.logger.warning("No owners are read for %s: %s.", ticket, type(error).__name__)
            return None
        mine = next((task for task in tasks if task.id == task_id), None)
        if mine is None:
            self.logger.warning("No owners are read: the task %s is not in the plan of %s.", task_id, ticket)
            return None
        others = {path for task in tasks if task.id != task_id for path in task.files}
        self.logger.info("Read the owners for the task %s of %s.", task_id, ticket)
        return FailureOwners(own=list(mine.files), other_files=sorted(others), open_tickets=open_tickets)
