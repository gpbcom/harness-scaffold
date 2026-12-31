from __future__ import annotations

# Standard library imports
from typing import List, Optional

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError
from tests.module.board.move.stand_in_tool import StandInTool


class ListingTool(StandInTool):
    """A project tool that lists the items it is given, or fails with the error it is given."""

    def __init__(self, listed: Optional[List[BoardItem]] = None, failure: Optional[SEProjectToolError] = None) -> None:
        super().__init__()
        self.listed: List[BoardItem] = list(listed or [])
        self.failure: Optional[SEProjectToolError] = failure
        self.listings: int = 0

    ############################
    # Publicly Exposed Methods #
    ############################

    async def list_items(self) -> List[BoardItem]:
        self.listings += 1
        if self.failure is not None:
            raise self.failure
        return list(self.listed)
