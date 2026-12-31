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
    """A stand-in tool whose calls run an event loop of their own, as the HTTP client of a real adapter does.

    Attributes:
        sent (List[str]): The name of each call that ran its event loop.
    """

    def __init__(self) -> None:
        """Create an empty tool."""
        super().__init__()
        self.sent: List[str] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _send(self, operation: str) -> None:
        """Run an event loop, which fails on a thread where one already runs.

        Args:
            operation (str): The call.
        """
        request = asyncio.sleep(0)
        try:
            asyncio.run(request)
        finally:
            request.close()
        self.sent.append(operation)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read_item(self, tool_id: str) -> Union[BoardItem, Degradation]:
        self._send("read_item")
        return super().read_item(tool_id)

    def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        self._send("assign")
        return super().assign(tool_id, account)

    def unassign(self, tool_id: str) -> Optional[Degradation]:
        self._send("unassign")
        return super().unassign(tool_id)

    def assignee(self, tool_id: str) -> Union[Optional[ToolAccount], Degradation]:
        self._send("assignee")
        return super().assignee(tool_id)

    def find_account(self, handle: str) -> Optional[ToolAccount]:
        self._send("find_account")
        return super().find_account(handle)
