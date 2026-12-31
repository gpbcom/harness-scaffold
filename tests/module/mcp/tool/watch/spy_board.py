from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# First-party imports
from hscaffold.model.module.board.watch.table.table import WatchTable
from hscaffold.module.board.watch.watch import BoardWatch


class SpyBoard(BoardWatch):
    """A board watch that records how it was read and answers a set table."""

    def __init__(self, root: Path, table: WatchTable) -> None:
        super().__init__(root)
        self.table = table
        self.refreshes: List[bool] = []

    async def read(self, refresh: bool = False) -> WatchTable:
        self.refreshes.append(refresh)
        return self.table
