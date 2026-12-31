from __future__ import annotations

# Standard library imports
import asyncio
from typing import List, Optional, Union

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.module.board.claim.stand_in_tool import StandInTool


class NetworkTool(StandInTool):
    """A stand-in tool whose calls suspend on the running event loop, as the HTTP client of a real adapter does.

    Attributes:
        sent (List[str]): The name of each call that reached the network.
    """

    def __init__(self) -> None:
        """Create an empty tool."""
        super().__init__()
        self.sent: List[str] = []

    ############################
    # Internal Helpers Methods #
    ############################

    async def _send(self, operation: str) -> None:
        """Yield to the event loop once, as a request does.

        Args:
            operation (str): The call.
        """
        await asyncio.sleep(0)
        self.sent.append(operation)

    ############################
    # Publicly Exposed Methods #
    ############################

    async def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        await self._send("read_item")
        return await super().read_item(tool_id)

    async def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        await self._send("assign")
        return await super().assign(tool_id, account)

    async def unassign(self, tool_id: str) -> Optional[Degradation]:
        await self._send("unassign")
        return await super().unassign(tool_id)

    async def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]:
        await self._send("assignee")
        return await super().assignee(tool_id)

    async def find_account(self, handle: str) -> Optional[ToolAccount]:
        await self._send("find_account")
        return await super().find_account(handle)
