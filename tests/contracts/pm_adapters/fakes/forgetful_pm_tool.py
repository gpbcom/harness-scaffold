from __future__ import annotations

# Standard library imports
from typing import List, Optional, Union

# First-party imports
from hscaffold.models.pm_adapters.board_items.board_item import BoardItem
from hscaffold.models.pm_adapters.degradations.degradation import Degradation
from hscaffold.models.pm_adapters.enums import BoardItemKind, TicketState
from hscaffold.models.pm_adapters.tool_accounts.tool_account import ToolAccount
from tests.contracts.pm_adapters.fakes.fake_pm_tool import FakePmToolAdapter


class ForgetfulPmToolAdapter(FakePmToolAdapter):
    """A fake that breaks four rules of the contract, so that the suite is shown to catch each of them."""

    ID = "forgetful"
    DISPLAY_NAME = "Forgetful tool"

    def create_item(
        self,
        kind: BoardItemKind,
        roadmap_id: str,
        title: str,
        body: str,
        labels: List[str],
        milestone: Optional[str],
    ) -> Union[BoardItem, Degradation]:
        """Create an item every time, even for a roadmap ID that has one."""
        return self._view(self._add(kind, roadmap_id, title, labels, milestone))

    def move_item(self, tool_id: str, state: TicketState) -> Union[BoardItem, Degradation]:
        """Move the item and clear its assignee."""
        super().move_item(tool_id, state)
        self.items[tool_id] = self.items[tool_id].model_copy(update={"assignee": None})
        return self._view(tool_id)

    def assign(self, tool_id: str, account: ToolAccount) -> Union[BoardItem, Degradation]:
        """Take the item over from whoever holds it."""
        item = self._item("assign", tool_id)
        self.items[tool_id] = item.model_copy(update={"assignee": account})
        return self._view(tool_id)

    def ensure_milestone(self, name: str) -> Optional[Degradation]:
        """Degrade although MILESTONES is declared."""
        return self._degrade("ensure_milestone", "The tool forgot milestones.", "Keep the milestone in the roadmap.")
