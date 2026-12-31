from __future__ import annotations

from typing import List, Union

from hscaffold.extension.adapter.pm.none.none import NoToolAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind


class StandInTool(NoToolAdapter):
    """A tool that holds one filed item of a fingerprint and records every other call."""

    def __init__(self, fingerprint: str) -> None:
        super().__init__()
        self.fingerprint = fingerprint
        self.reads: List[str] = []
        self.calls: List[str] = []

    def _no_op(self, operation: str) -> Degradation:
        self.calls.append(operation)
        return super()._no_op(operation)

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self.reads.append(tool_id)
        return BoardItem(
            roadmap_id="T1.01",
            kind=BoardItemKind.TICKET,
            title="A filed bug",
            tool_id=tool_id,
            labels=[f"qa-fp-{self.fingerprint}", "bug"],
        )
