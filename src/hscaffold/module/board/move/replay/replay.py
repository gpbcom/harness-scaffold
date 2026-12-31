from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.cache.pending.pending import PendingMove
from hscaffold.model.module.board.register.register import BoardRegister


class PendingReplay:
    """Replay the moves the cache kept pending while the tool was down (UC-F6-02 error flows 4a and 4b).

    Attributes:
        adapter (ProjectToolAdapter): The project tool.
        logger (Logger): Logger instance.
    """

    def __init__(self, adapter: ProjectToolAdapter, logger: Optional[Logger] = None) -> None:
        """Create the replay.

        Args:
            adapter (ProjectToolAdapter): The project tool.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.adapter = adapter
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    async def _replay_move(self, cache: BoardCache, register: BoardRegister, move: PendingMove) -> BoardCache:
        """Replay one pending move.

        Args:
            cache (BoardCache): The cache.
            register (BoardRegister): The tracked board.
            move (PendingMove): The pending move.

        Returns:
            BoardCache: The cache with the move made, kept pending on a failure, or dropped when it has no item.
        """
        record = register.find(move.roadmap_id)
        if record is None or record.tool_id is None:
            self.logger.warning("Dropped the pending move of %s, which has no item.", move.roadmap_id)
            others = [item for item in cache.pending if item.roadmap_id != move.roadmap_id]
            return BoardCache(entries=cache.entries, pending=others)
        try:
            await self.adapter.move_item(record.tool_id, move.state)
        except SEProjectToolError as error:
            self.logger.warning("The pending move of %s is kept after %s.", move.roadmap_id, type(error).__name__)
            return cache
        self.logger.info("Replayed the pending move of %s to %s.", move.roadmap_id, move.state.value)
        return cache.moved(move.roadmap_id, move.state)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def replay(self, cache: BoardCache, register: BoardRegister, skip: str) -> BoardCache:
        """Replay each pending move in order, but that of one item.

        Args:
            cache (BoardCache): The cache.
            register (BoardRegister): The tracked board.
            skip (str): The roadmap id whose pending move is left alone, because it is moved anew.

        Returns:
            BoardCache: The new cache.
        """
        moves = [move for move in cache.pending if move.roadmap_id != skip]
        self.logger.debug("Replaying %d pending moves.", len(moves))
        for move in moves:
            cache = await self._replay_move(cache, register, move)
        return cache
