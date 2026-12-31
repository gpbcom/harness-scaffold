from __future__ import annotations

# Standard library imports
import time
from typing import List, Optional, Union

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from tests.module.board.move.stand_in_tool import StandInTool


class StandInPacedTool(StandInTool):
    """A stand-in tool that times its moves and refuses the items it is told to."""

    def __init__(self, mapping: Optional[ColumnMapping] = None) -> None:
        super().__init__(mapping=mapping)
        self.move_times_s: List[float] = []
        self.refused_ids: List[str] = []

    ############################
    # Publicly Exposed Methods #
    ############################

    def tool_id(self, roadmap_id: str) -> str:
        return next(tool_id for tool_id, item in self.items.items() if item.roadmap_id == roadmap_id)

    def moves_of(self, roadmap_id: str) -> List[str]:
        prefix = f"move {self.tool_id(roadmap_id)} "
        return [call for call in self.calls if call.startswith(prefix)]

    async def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        if tool_id in self.refused_ids:
            raise SEProjectToolRefusedError(self.ID, "move_item", "The tool refuses the move.", "Move it by hand.")
        result = await super().move_item(tool_id, state)
        self.move_times_s.append(time.monotonic())
        return result
