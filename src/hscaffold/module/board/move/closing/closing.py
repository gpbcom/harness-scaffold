from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import LineKind
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import PmCapability
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.register.register import BoardRegister


class BoardClosing:
    """Close the items of a ticket that is done (UC-F6-02 step 7, FL-F6-01 step 6).

    Attributes:
        LINE (ClassVar[str]): The line printed when an item or a milestone cannot be closed.
        adapter (ProjectToolAdapter): The project tool.
        console (TerminalConsole): The writer of the console lines.
        logger (Logger): Logger instance.
    """

    LINE: ClassVar[str] = "{item} cannot be closed: {cause} It stays Done."

    def __init__(self, adapter: ProjectToolAdapter, console: TerminalConsole, logger: Optional[Logger] = None) -> None:
        """Create the closing.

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

    def _refuse(self, item: str, cause: str) -> None:
        """Report that an item or a milestone cannot be closed.

        Args:
            item (str): The roadmap id of the item, or the name of the milestone.
            cause (str): Why it cannot be closed.
        """
        self.logger.warning("%s cannot be closed.", item)
        self.console.line(LineKind.WARNING, self.LINE.format(item=item, cause=cause))

    def _complete_parent(
        self, cache: BoardCache, register: BoardRegister, record: BoardRecord
    ) -> Optional[BoardRecord]:
        """Find the parent of an item when all of its children are closed.

        Args:
            cache (BoardCache): The cache.
            register (BoardRegister): The tracked board.
            record (BoardRecord): The record of one child.

        Returns:
            Optional[BoardRecord]: The parent to close, or ``None``.
        """
        parent = register.find(record.parent) if record.parent else None
        if parent is None:
            self.logger.debug("%s has no parent on the board.", record.roadmap_id)
            return None
        if not all(cache.is_closed(item.roadmap_id) for item in register.items if item.parent == parent.roadmap_id):
            self.logger.debug("%s still has open items.", parent.roadmap_id)
            return None
        return parent

    async def _close_item(self, cache: BoardCache, record: BoardRecord) -> BoardCache:
        """Close one item, unless the cache holds it as closed.

        Args:
            cache (BoardCache): The cache.
            record (BoardRecord): The record of the item.

        Returns:
            BoardCache: The cache where the item is closed, or the cache unchanged when it cannot be.
        """
        if cache.is_closed(record.roadmap_id):
            self.logger.debug("%s is already closed.", record.roadmap_id)
            return cache
        if record.tool_id is None:
            self.logger.debug("%s has no item on the board, so it is not closed.", record.roadmap_id)
            return cache
        try:
            result = await self.adapter.close_item(record.tool_id)
        except SEProjectToolError as error:
            self._refuse(record.roadmap_id, error.cause)
            return cache
        if isinstance(result, Degradation):
            self._refuse(record.roadmap_id, result.reason)
            return cache
        self.logger.info("Closed %s.", record.roadmap_id)
        return cache.closed_item(record.roadmap_id)

    async def _close_milestone(self, milestone: str) -> None:
        """Close the milestone of a closed phase, when the tool has milestones.

        Args:
            milestone (str): The name of the milestone.
        """
        if PmCapability.MILESTONES not in self.adapter.CAPABILITIES:
            self.logger.debug("The tool has no milestones.")
            return
        try:
            result = await self.adapter.close_milestone(milestone)
        except SEProjectToolError as error:
            self._refuse(milestone, error.cause)
            return
        if result is not None:
            self._refuse(milestone, result.reason)
            return
        self.logger.info("Closed the milestone %s.", milestone)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def close(self, cache: BoardCache, register: BoardRegister, record: BoardRecord) -> BoardCache:
        """Close a ticket's item, then the epic, the phase and the milestone left with nothing open.

        Args:
            cache (BoardCache): The cache.
            register (BoardRegister): The tracked board.
            record (BoardRecord): The record of the done ticket.

        Returns:
            BoardCache: The new cache.
        """
        cache = await self._close_item(cache, record)
        if not cache.is_closed(record.roadmap_id):
            self.logger.debug("%s stays open, so no parent is closed.", record.roadmap_id)
            return cache
        epic = self._complete_parent(cache, register, record)
        if epic is None:
            return cache
        cache = await self._close_item(cache, epic)
        if not cache.is_closed(epic.roadmap_id):
            self.logger.debug("%s stays open, so its phase is not closed.", epic.roadmap_id)
            return cache
        phase = self._complete_parent(cache, register, epic)
        if phase is None or cache.is_closed(phase.roadmap_id):
            self.logger.debug("No phase is left to close.")
            return cache
        cache = await self._close_item(cache, phase)
        if cache.is_closed(phase.roadmap_id) and phase.milestone:
            await self._close_milestone(phase.milestone)
        return cache
