from __future__ import annotations

# Standard library imports
from typing import List, Union

# First-party imports
from hscaffold.extension.adapter.pm.none.none import NoToolAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolError


class StandInTool(NoToolAdapter):
    """A tool that answers ``read_item`` as told, and records every other operation called.

    Notes:
        - Every operation of ``NoToolAdapter`` but ``read_item`` goes through ``_no_op``, so recording there catches
          each of them, the writes included.
    """

    def __init__(self, answer: Union[BoardItem, Degradation, SEProjectToolError]) -> None:
        super().__init__()
        self.answer = answer
        self.reads: List[str] = []
        self.others: List[str] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _no_op(self, operation: str) -> Degradation:
        self.others.append(operation)
        return super()._no_op(operation)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self.reads.append(tool_id)
        if isinstance(self.answer, SEProjectToolError):
            raise self.answer
        return self.answer
