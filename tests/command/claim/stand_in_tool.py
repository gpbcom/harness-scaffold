from __future__ import annotations

from typing import Dict, Optional, Union

from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolClaimedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.extension.adapter.pm.stub_pm_tool import StubPmToolAdapter


class StandInTool(StubPmToolAdapter):
    """An in-memory project tool: items by tool id, accounts by handle, and one holder per item."""

    def __init__(self) -> None:
        super().__init__()
        self.items: Dict[str, BoardItem] = {}
        self.accounts: Dict[str, ToolAccount] = {}

    def add_account(self, handle: str, display_name: str) -> ToolAccount:
        account = ToolAccount(id=f"tool-{handle}", display_name=display_name, handle=handle)
        self.accounts[handle] = account
        return account

    def add_item(self, tool_id: str, roadmap_id: str, holder: Optional[ToolAccount] = None) -> BoardItem:
        item = BoardItem(roadmap_id=roadmap_id, kind=BoardItemKind.TICKET, title="A ticket", tool_id=tool_id)
        self.items[tool_id] = item.model_copy(update={"assignee": holder})
        return self.items[tool_id]

    def holder_of(self, tool_id: str) -> Optional[ToolAccount]:
        return self.items[tool_id].assignee

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        held = self.items[tool_id].assignee
        if held is not None and held.id != account.id:
            raise SEProjectToolClaimedError(
                self.ID, "assign", f"The item is held by {held.handle}.", "Ask the holder to hand it over."
            )
        self.items[tool_id] = self.items[tool_id].model_copy(update={"assignee": account})
        return self.items[tool_id]

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        self.items[tool_id] = self.items[tool_id].model_copy(update={"assignee": None})
        return None

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        return self.accounts.get(handle)

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        return self.items[tool_id]
