from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister
from hscaffold.module.board.column.parent.parent import ParentColumn


class ParentMove:
    """Move the epic and the phase when the column their children give changes (UC-F6-02 step 6, BR-F6-06).

    Attributes:
        LINE (ClassVar[str]): The line printed when the move of a parent is pending.
        adapter (ProjectToolAdapter): The project tool.
        console (TerminalConsole): The writer of the console lines.
        logger (Logger): Logger instance.
    """

    LINE: ClassVar[str] = "The move of {item} to {state} is pending: {cause}"

    def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the parent moves.

        Args:
            adapter (ProjectToolAdapter): The project tool.
            console (TerminalConsole): The writer of the console lines.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.adapter = adapter
        self.console = console
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _move(self, cache: BoardCache, parent: BoardRecord, state: TicketState) -> BoardCache:
        """Move one parent when its column changes.

        Args:
            cache (BoardCache): The cache.
            parent (BoardRecord): The epic or the phase.
            state (TicketState): The column its children give.

        Returns:
            BoardCache: The cache with the parent moved, or its move queued on a failure.
        """
        if state == cache.state_of(parent.roadmap_id):
            self.logger.debug("%s stays %s.", parent.roadmap_id, state.value)
            return cache
        if parent.tool_id is None:
            self.logger.debug("%s has no item on the board, so it is not moved.", parent.roadmap_id)
            return cache
        try:
            await self.adapter.move_item(parent.tool_id, state)
        except SEProjectToolError as error:
            self.logger.warning("The move of %s is pending after %s.", parent.roadmap_id, type(error).__name__)
            line = self.LINE.format(item=parent.roadmap_id, state=state.value, cause=error.cause)
            self.console.line(LineKind.WARNING, line)
            return cache.queued(parent.roadmap_id, state)
        self.logger.info("Moved %s to %s.", parent.roadmap_id, state.value)
        return cache.moved(parent.roadmap_id, state)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def follow(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache:
        """Move the epic, then the phase, of a ticket to the column their children give.

        Args:
            cache (BoardCache): The cache, which holds the column of the moved ticket.
            register (BoardRegister): The tracked board.
            record (BoardRecord): The record of the moved ticket.

        Returns:
            BoardCache: The new cache.
        """
        epic = register.find(record.parent) if record.parent else None
        if epic is None:
            self.logger.debug("%s has no epic on the board.", record.roadmap_id)
            return cache
        epic_state = ParentColumn().state(
            [
                cache.state_of(item.roadmap_id) or TicketState.BACKLOG
                for item in register.items
                if item.kind == BoardItemKind.TICKET and item.parent == epic.roadmap_id
            ]
        )
        cache = await self._move(cache, epic, epic_state)
        phase = register.find(epic.parent) if epic.parent else None
        if phase is None:
            self.logger.debug("%s has no phase on the board.", epic.roadmap_id)
            return cache
        phase_state = ParentColumn().state(
            [
                epic_state
                if item.roadmap_id == epic.roadmap_id
                else cache.state_of(item.roadmap_id) or TicketState.BACKLOG
                for item in register.items
                if item.kind == BoardItemKind.EPIC and item.parent == phase.roadmap_id
            ]
        )
        return await self._move(cache, phase, phase_state)
