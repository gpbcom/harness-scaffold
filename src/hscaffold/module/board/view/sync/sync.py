from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Dict, List, Optional

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError
from hscaffold.model.module.board.cache.cache import BoardCache
from hscaffold.model.module.board.cache.entry.entry import CacheEntry
from hscaffold.model.module.board.cache.entry.exception import SECacheEntryInvalidRoadmapId
from hscaffold.module.board.move.cache.cache import BoardCacheFile
from hscaffold.module.board.move.exception import SEBoardMoveCacheUnwritable


class BoardSync:
    """Refresh the untracked board cache from the board tool (UC-F6-03).

    Attributes:
        adapter (ProjectToolAdapter): The board tool.
        cache_file (BoardCacheFile): The board cache.
        logger (Logger): Logger instance.

    Notes:
        - **The board cache is the only file written**, so no tracked file changes (BR-F6-02).
        - **No credential or item content is ever logged**, only counts and types of errors.
    """

    def __init__(
        self, adapter: ProjectToolAdapter, cache_file: BoardCacheFile, logger: Optional[Logger] = None
    ) -> None:
        """Create the refresh.

        Args:
            adapter (ProjectToolAdapter): The board tool.
            cache_file (BoardCacheFile): The board cache.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.adapter = adapter
        self.cache_file = cache_file
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _entries(self, items: List[BoardItem]) -> List[CacheEntry]:
        """Build the cache entries of the items of the board.

        Args:
            items (List[BoardItem]): The items the board tool lists.

        Returns:
            List[CacheEntry]: One entry per roadmap id, that of the first item seen.

        Notes:
            - An item whose roadmap id is no phase, epic or ticket id cannot be cached and is left out.
        """
        entries: Dict[str, CacheEntry] = {}
        left_out = 0
        for item in items:
            try:
                entry = CacheEntry(roadmap_id=item.roadmap_id, column=item.column, closed=item.closed)
            except SECacheEntryInvalidRoadmapId:
                left_out += 1
                continue
            entries.setdefault(entry.roadmap_id, entry)
        if left_out:
            self.logger.warning("Left %d items with no roadmap id out of the board cache.", left_out)
        self.logger.debug("Built %d entries from %d items.", len(entries), len(items))
        return list(entries.values())

    ############################
    # Publicly Exposed Methods #
    ############################

    async def sync(self, cache: BoardCache) -> Optional[BoardCache]:
        """Read the cards of the board and rewrite the board cache.

        Args:
            cache (BoardCache): The current cache, whose pending moves are kept.

        Returns:
            Optional[BoardCache]: The fresh cache, even when it cannot be written, or ``None`` when the board tool
            cannot be read, in which case nothing changes (UC-F6-03, 3a).
        """
        try:
            items = await self.adapter.list_items()
        except SEProjectToolError as error:
            self.logger.warning("The board cannot be read, the cache is kept: %s.", type(error).__name__)
            return None
        fresh = BoardCache(entries=self._entries(items), pending=cache.pending)
        try:
            self.cache_file.write(fresh)
        except SEBoardMoveCacheUnwritable as error:
            self.logger.warning("The refreshed board cache is not saved: %s.", type(error).__name__)
            return fresh
        self.logger.info("Refreshed the board cache with %d entries.", len(fresh.entries))
        return fresh
