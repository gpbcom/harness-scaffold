from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, List, Optional, Set, Union

# First-party imports
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolUnreachableError
from tests.extension.adapter.pm.stub_pm_tool import StubPmToolAdapter


class StandInBoardTool(StubPmToolAdapter):
    """A project tool that holds a board and the comments of its items, which several rules may share.

    Attributes:
        INTERFACE_VERSION (ClassVar[str]): ``2``, the version with coroutines.
        items (List[BoardItem]): The items of the board.
        item_comments (Dict[str, List[str]]): The comment bodies of each tool item id, oldest first.
        reachable (bool): Whether the tool can be reached.
        degraded (Set[str]): The operations that degrade, among ``comment`` and ``comments``.
        calls (List[str]): The operations called.
    """

    INTERFACE_VERSION: ClassVar[str] = "2"

    def __init__(self) -> None:
        """Create a reachable tool with an empty board."""
        super().__init__()
        self.items: List[BoardItem] = []
        self.item_comments: Dict[str, List[str]] = {}
        self.reachable = True
        self.degraded: Set[str] = set()
        self.calls: List[str] = []

    ############################
    # Internal Helpers Methods #
    ############################

    def _call(self, operation: str) -> None:
        """Record a call, and fail it when the tool is off.

        Args:
            operation (str): The operation called.

        Raises:
            SEProjectToolUnreachableError: When the tool is off.
        """
        self.calls.append(operation)
        if not self.reachable:
            self.logger.error("The stand-in tool is off.")
            raise SEProjectToolUnreachableError(self.ID, operation, "The tool is off.", "Switch the tool on.")

    def _degradation(self, operation: str) -> Degradation:
        """Build the degradation of an operation.

        Args:
            operation (str): The operation.

        Returns:
            Degradation: The degradation.
        """
        return Degradation(adapter=self.ID, operation=operation, reason="It is degraded.", instead="Nothing.")

    ############################
    # Publicly Exposed Methods #
    ############################

    async def list_items(self) -> List[BoardItem]:
        """List the items of the board.

        Returns:
            List[BoardItem]: A copy of the items.
        """
        self._call("list_items")
        return list(self.items)

    async def comment(self, tool_id: str, body: str) -> Optional[Degradation]:
        """Add a comment to an item.

        Args:
            tool_id (str): The tool's id of the item.
            body (str): The body of the comment.

        Returns:
            Optional[Degradation]: A degradation when ``comment`` is degraded, else ``None``.
        """
        self._call("comment")
        if "comment" in self.degraded:
            return self._degradation("comment")
        self.item_comments.setdefault(tool_id, []).append(body)
        return None

    async def comments(self, tool_id: str) -> Union[List[str], Degradation]:
        """Read the comments of an item.

        Args:
            tool_id (str): The tool's id of the item.

        Returns:
            Union[List[str], Degradation]: A degradation when ``comments`` is degraded, else a copy of the bodies.
        """
        self._call("comments")
        if "comments" in self.degraded:
            return self._degradation("comments")
        return list(self.item_comments.get(tool_id, []))
