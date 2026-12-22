from __future__ import annotations

# Standard library imports
from typing import ClassVar, Dict, Optional

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.pm.assignee import ItemAssignee
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount


class StandInAssignee(ItemAssignee):
    """An assignee reader whose raw issue is a plain dictionary.

    Attributes:
        ADAPTER_ID (ClassVar[str]): ``stand-in``.
    """

    ADAPTER_ID: ClassVar[str] = "stand-in"

    def holder(self, issue: Dict[str, JsonValue]) -> Optional[ToolAccount]:
        """Read the account that holds the issue.

        Args:
            issue (Dict[str, JsonValue]): The raw issue, with an optional ``holder`` of ``id`` and ``name``.

        Returns:
            Optional[ToolAccount]: The holder, or ``None`` when the issue has none.
        """
        raw = issue.get("holder")
        if not isinstance(raw, dict):
            return None
        return ToolAccount(id=str(raw["id"]), display_name=str(raw["name"]))
