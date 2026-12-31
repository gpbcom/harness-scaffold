from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.move.pace.pace import WritePace


class WaitingMove:
    """Move to Ready the tickets whose last prerequisite became Done (UC-F6-02 step 6, BR-F6-07).

    Attributes:
        LINE (ClassVar[str]): The one line printed for the waiting moves kept pending.
        DEGRADED_LINE (ClassVar[str]): The line printed when the tool cannot move a card.
        adapter (ProjectToolAdapter): The project tool.
        console (TerminalConsole): The writer of the console lines.
        pace (WritePace): The pace that spaces the card writes.
        logger (Logger): Logger instance.

    Notes:
        - Only a card in Backlog, or in no column, moves: the move the full sync would make (D47).
        - **No tracked file is written**: only a new cache is returned (BR-F6-02).
    """

    LINE: ClassVar[str] = (
        "The moves of {tickets} to {state} are pending: {cause} "  # noqa: E501
        "The next move replays them."
    )
    DEGRADED_LINE: ClassVar[str] = "{operation}: {reason} Instead: {instead}"

    def __init__(
        self,
        adapter: ProjectToolAdapter,
        console: TerminalConsole,
        pace: WritePace,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the waiting moves.

        Args:
            adapter (ProjectToolAdapter): The project tool.
            console (TerminalConsole): The writer of the console lines.
            pace (WritePace): The pace that spaces the card writes.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.adapter = adapter
        self.console = console
        self.pace = pace
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _move(self, cache: BoardCache, roadmap_id: str, tool_id: str) -> BoardCache:
        """Move one card to Ready, unless a person moved or closed it.

        Args:
            cache (BoardCache): The cache.
            roadmap_id (str): The roadmap id of the ticket.
            tool_id (str): The id of its item in the project tool.

        Returns:
            BoardCache: The cache with the ticket in Ready, or the cache unchanged when the card is left as it is.

        Notes:
            - An ``SEProjectToolError`` of the tool goes through to the caller.
        """
        item = await self.adapter.read_item(tool_id)
        if not isinstance(item, Degradation) and (item.closed or item.column not in (None, TicketState.BACKLOG)):
            self.logger.info("%s was moved or closed by hand, so it is left as it is.", roadmap_id)
            return cache
        self.pace.wait()
        result = await self.adapter.move_item(tool_id, TicketState.READY)
        if isinstance(result, Degradation):
            self.logger.warning("The tool cannot move %s.", roadmap_id)
            line = self.DEGRADED_LINE.format(operation=result.operation, reason=result.reason, instead=result.instead)
            self.console.line(LineKind.WARNING, line)
        else:
            self.logger.info("Moved %s to %s.", roadmap_id, TicketState.READY.value)
        return cache.moved(roadmap_id, TicketState.READY)

    ############################
    # Publicly Exposed Methods #
    ############################

    def waiting(self, register: BoardRegister, roadmap_id: str) -> List[BoardRecord]:
        """Find the tickets that a ticket blocks.

        Args:
            register (BoardRegister): The tracked board.
            roadmap_id (str): The roadmap id of the prerequisite.

        Returns:
            List[BoardRecord]: The blocked tickets, in register order.
        """
        return [
            record
            for record in register.items
            if record.kind == BoardItemKind.TICKET and roadmap_id in record.blocked_by
        ]

    def ready(self, cache: BoardCache, record: BoardRecord) -> bool:
        """Tell whether a blocked ticket can move to Ready.

        Args:
            cache (BoardCache): The cache.
            record (BoardRecord): The record of the ticket.

        Returns:
            bool: Whether it has prerequisites, all of them are Done, and it is open in Backlog or in no column.
        """
        return (
            bool(record.blocked_by)
            and all(cache.state_of(roadmap_id) == TicketState.DONE for roadmap_id in record.blocked_by)
            and cache.state_of(record.roadmap_id) in (None, TicketState.BACKLOG)
            and not cache.is_closed(record.roadmap_id)
        )

    async def unblock(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache:
        """Move to Ready each ticket whose last prerequisite is the done ticket.

        Args:
            cache (BoardCache): The cache, which holds the done ticket as Done.
            register (BoardRegister): The tracked board.
            record (BoardRecord): The record of the done ticket.

        Returns:
            BoardCache: The new cache, with the moves the tool did not receive pending.

        Notes:
            - The first failure of the tool stops the calls, and never raises.
        """
        tickets = [
            (item.roadmap_id, item.tool_id)
            for item in self.waiting(register, record.roadmap_id)
            if item.tool_id is not None and self.ready(cache, item)
        ]
        self.logger.debug("%d tickets are ready after %s.", len(tickets), record.roadmap_id)
        for position, (roadmap_id, tool_id) in enumerate(tickets):
            try:
                cache = await self._move(cache, roadmap_id, tool_id)
            except SEProjectToolError as error:
                kept = [ticket for ticket, _ in tickets[position:]]
                self.logger.warning("%d moves are pending after %s.", len(kept), type(error).__name__)
                for ticket in kept:
                    cache = cache.queued(ticket, TicketState.READY)
                line = self.LINE.format(tickets=", ".join(kept), state=TicketState.READY.value, cause=error.cause)
                self.console.line(LineKind.WARNING, line)
                break
        return cache
