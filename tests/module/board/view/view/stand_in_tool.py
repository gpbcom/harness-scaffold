from __future__ import annotations

# Standard library imports
from typing import List

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from tests.module.board.move.stand_in_tool import StandInTool


class ListingTool(StandInTool):
    """The in-memory project tool that also records each listing of its cards, and fails it when unreachable."""

    ############################
    # Publicly Exposed Methods #
    ############################

    def add_card(self, ticket: str, column: TicketState) -> None:
        number = f"#{len(self.items) + 1}"
        self.add_item(
            BoardItem(roadmap_id=ticket, kind=BoardItemKind.TICKET, title=ticket, tool_id=number, column=column)
        )

    async def list_items(self) -> List[BoardItem]:
        self.calls.append("list_items")
        return await super().list_items()
