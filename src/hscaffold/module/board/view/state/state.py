from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional, Sequence, Set

# First-party imports
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.view.state.entry.entry import StateEntry
from hscaffold.model.module.board.view.state.state import BoardStates
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from hscaffold.module.ticket.start.rule.done.done import DoneTickets
from hscaffold.module.ticket.start.rule.record.record import TicketRunRecord


class TicketStateReader:
    """Give each ticket its column: the cached one, or the one the files and the repository give (BR-F6-06).

    Attributes:
        TICKETS_FOLDER (ClassVar[str]): The folder of the tickets, from the root.
        root (Path): The main checkout.
        done (DoneTickets): The reader of the merged and finished tickets.
        record (TicketRunRecord): The reader of the runs of the tickets.
        logger (Logger): The logger of the class.

    Notes:
        - It only reads: nothing is written (BR-F6-02).
    """

    TICKETS_FOLDER: ClassVar[str] = "docs/tickets"

    def __init__(
        self,
        root: Path,
        config: HarnessConfig,
        done: Optional[DoneTickets] = None,
        record: Optional[TicketRunRecord] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            root (Path): The main checkout.
            config (HarnessConfig): The configuration of the project, which names the development branch.
            done (Optional[DoneTickets]): The reader of the done tickets, a new one when ``None``.
            record (Optional[TicketRunRecord]): The reader of the runs, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.done = done if done else DoneTickets(root, config.git.development_branch)
        self.record = record if record else TicketRunRecord(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _computed(self, ticket: BoardRecord, merged: Set[str], finished: Set[str]) -> TicketState:
        """Compute the column of a ticket from the files and the repository, the first rule that holds.

        Args:
            ticket (BoardRecord): The record of the ticket.
            merged (Set[str]): The tickets merged on the development branch.
            finished (Set[str]): The tickets whose push line is approved.

        Returns:
            TicketState: The column.
        """
        ticket_id = ticket.roadmap_id
        match ticket_id:
            case _ if ticket_id in merged:
                self.logger.debug("Ticket %s is merged on the development branch.", ticket_id)
                state = TicketState.DONE
            case _ if ticket_id in finished or await self.record.complete(ticket_id):
                self.logger.debug("Ticket %s has its push approved or its run complete.", ticket_id)
                state = TicketState.IN_REVIEW
            case _ if await self.record.started(ticket_id):
                self.logger.debug("Ticket %s has a run started.", ticket_id)
                state = TicketState.RUNNING
            case _ if TicketPlanFile(self.root / self.TICKETS_FOLDER / ticket_id).exists():
                self.logger.debug("Ticket %s has a plan.", ticket_id)
                state = TicketState.PLANNED
            case _ if all(prerequisite in merged or prerequisite in finished for prerequisite in ticket.blocked_by):
                self.logger.debug("Ticket %s has every prerequisite done.", ticket_id)
                state = TicketState.READY
            case _:
                self.logger.debug("Ticket %s waits for a prerequisite.", ticket_id)
                state = TicketState.BACKLOG
        return state

    ############################
    # Publicly Exposed Methods #
    ############################

    async def states(self, records: Sequence[BoardRecord], cache: BoardCache) -> BoardStates:
        """Give the column of each ticket among the records.

        Args:
            records (Sequence[BoardRecord]): The items of the board, of which only the tickets are kept.
            cache (BoardCache): The cache of the board, empty when no project-management tool is configured.

        Returns:
            BoardStates: The column of each ticket, in the order of the records.
        """
        merged = await self.done.merged()
        finished = self.done.finished()
        states: Dict[str, TicketState] = {}
        for ticket in records:
            if ticket.kind != BoardItemKind.TICKET:
                continue
            cached = cache.state_of(ticket.roadmap_id)
            states[ticket.roadmap_id] = cached if cached else await self._computed(ticket, merged, finished)
        self.logger.info("Read the states of %d tickets.", len(states))
        return BoardStates(entries=[StateEntry(roadmap_id=key, state=value) for key, value in states.items()])
