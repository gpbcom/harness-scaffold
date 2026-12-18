from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# First-party imports
from hscaffold.extension.adapter.ai.layout import RuleLayout


class AgentsMdRuleLayout(RuleLayout):
    """Where and how the rules of the common layer are written: in its ``AGENTS.md``.

    Attributes:
        TOOL_ID (ClassVar[str]): The ID of the common layer adapter, written here to avoid a circular import.
        PATH (ClassVar[str]): The instructions file of the common layer.
        BYTES_MAX (ClassVar[Optional[int]]): The byte budget of what every session loads (BR-F7-02).
    """

    TOOL_ID: ClassVar[str] = "agents-md"
    PATH: ClassVar[str] = "AGENTS.md"
    BYTES_MAX: ClassVar[Optional[int]] = 12000

    ############################
    # Internal Helpers Methods #
    ############################

    def _frame(self, block: str) -> str:
        """Build the whole text of a new file holding only the block.

        Args:
            block (str): The block of rules.

        Returns:
            str: The block unchanged.
        """
        return block
