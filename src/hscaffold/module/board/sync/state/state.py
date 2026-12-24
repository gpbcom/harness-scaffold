from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, FrozenSet, Optional, Set, Tuple

# First-party imports
from hscaffold.core.git.exception import SEGitError
from hscaffold.core.git.process.process import GitProcess
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.cache.entry.entry import CacheEntry
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.branch.ticket.ticket import BranchTicket
from hscaffold.module.board.column.parent.parent import ParentColumn
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.start.rule.done.done import DoneTickets
from hscaffold.module.ticket.start.rule.record.record import TicketRunRecord


class TicketStates:
    """Give each ticket, epic and phase of the board the column the repository gives it (UC-F6-02 A1, FL-F6-01).

    Attributes:
        TICKETS_FOLDER (ClassVar[str]): The folder of the tickets, from the root.
        KEPT (ClassVar[FrozenSet[TicketState]]): The cached columns kept until the repository shows a later one.
        COMMITTED_LOG (ClassVar[Tuple[str, ...]]): The Git arguments that list the subjects of every branch.
        root (Path): The main checkout.
        development_branch (str): The development branch.
        git (GitProcess): The Git runner.
        done (DoneTickets): The reader of the merged tickets.
        runs (TicketRunRecord): The reader of the run journals.
        logger (Logger): The logger of the class.

    Notes:
        - It reads the repository only: it calls no project tool and writes no file (BR-F6-02).
    """

    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"
    KEPT: ClassVar[FrozenSet[TicketState]] = frozenset({TicketState.RUNNING, TicketState.IN_REVIEW})
    COMMITTED_LOG: ClassVar[Tuple[str, ...]] = ("log", "--format=%s", "--branches", "--remotes")

    def __init__(
        self,
        root: Path,
        development_branch: str,
        git: Optional[GitProcess] = None,
        done: Optional[DoneTickets] = None,
        runs: Optional[TicketRunRecord] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            root (Path): The main checkout.
            development_branch (str): The development branch.
            git (Optional[GitProcess]): The Git runner, a new one when ``None``.
            done (Optional[DoneTickets]): The reader of the merged tickets, a new one when ``None``.
            runs (Optional[TicketRunRecord]): The reader of the run journals, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.development_branch = development_branch
        self.git = git if git else GitProcess()
        self.done = done if done else DoneTickets(root, development_branch, self.git)
        self.runs = runs if runs else TicketRunRecord(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _ticket(
        self, record: BoardRecord, cache: BoardCache, merged: Set[str], committed: Set[str]
    ) -> TicketState:
        """Give the column of one ticket, the first that applies.

        Args:
            record (BoardRecord): The record of the ticket.
            cache (BoardCache): The cache as it was before.
            merged (Set[str]): The tickets merged on the development branch.
            committed (Set[str]): The tickets with a commit on any branch.

        Returns:
            TicketState: The column.
        """
        ticket_id = record.roadmap_id
        cached = cache.state_of(ticket_id)
        if ticket_id in merged:
            state = TicketState.DONE
        elif ticket_id in committed:
            state = TicketState.IN_REVIEW
        elif cached is not None and cached in self.KEPT:
            state = cached
        elif await self.runs.started(ticket_id):
            state = TicketState.RUNNING
        elif self.planned(ticket_id):
            state = TicketState.PLANNED
        elif merged.issuperset(record.blocked_by):
            state = TicketState.READY
        else:
            state = TicketState.BACKLOG
        self.logger.debug("The repository gives %s the state %s.", ticket_id, state.value)
        return state

    ############################
    # Publicly Exposed Methods #
    ############################

    def planned(self, ticket_id: str) -> bool:
        """Tell whether a ticket has a written plan, approved or not.

        Args:
            ticket_id (str): The ticket.

        Returns:
            bool: ``True`` when the folder of the ticket holds a plan.
        """
        return TicketPlanFile(self.root / self.TICKETS_FOLDER / ticket_id).exists()

    async def committed(self) -> Set[str]:
        """List the tickets with a commit on any local or remote branch.

        Returns:
            Set[str]: Their IDs, empty when Git cannot read the branches.
        """
        try:
            output = await self.git.call(list(self.COMMITTED_LOG), self.root)
        except SEGitError as error:
            self.logger.warning("Cannot read the committed tickets: %s", type(error).__name__)
            return set()
        tickets = BranchTicket().done(output.splitlines())
        self.logger.info("%d tickets are committed.", len(tickets))
        return tickets

    async def recompute(self, register: BoardRegister, cache: BoardCache) -> BoardCache:
        """Work out the column of every record of the board from the repository.

        Args:
            register (BoardRegister): The tracked board.
            cache (BoardCache): The cache as it was before.

        Returns:
            BoardCache: A cache with one open entry per record and no pending move.
        """
        merged = await self.done.merged()
        committed = await self.committed()
        states: Dict[str, TicketState] = {}
        for record in register.items:
            if record.kind == BoardItemKind.TICKET:
                states[record.roadmap_id] = await self._ticket(record, cache, merged, committed)
        for kind, child_kind in ((BoardItemKind.EPIC, BoardItemKind.TICKET), (BoardItemKind.PHASE, BoardItemKind.EPIC)):
            for record in register.items:
                if record.kind != kind:
                    continue
                states[record.roadmap_id] = ParentColumn().state(
                    [
                        states[child.roadmap_id]
                        for child in register.items
                        if child.kind == child_kind and child.parent == record.roadmap_id
                    ]
                )
                self.logger.debug(
                    "The children give %s the state %s.", record.roadmap_id, states[record.roadmap_id].value
                )
        self.logger.info("Gave %d items of the board their state.", len(states))
        return BoardCache(
            entries=[CacheEntry(roadmap_id=roadmap_id, column=states[roadmap_id]) for roadmap_id in sorted(states)]
        )
