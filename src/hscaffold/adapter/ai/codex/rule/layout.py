from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# First-party imports
from hscaffold.module.rule.render.layout.layout import RuleLayout


class CodexRuleLayout(RuleLayout):
    """Where and how the rules of Codex are written: in its ``AGENTS.md``.

    Attributes:
        TOOL_ID (ClassVar[str]): The ID of the Codex adapter, written here to avoid a circular import.
        PATH (ClassVar[str]): The instructions file of Codex.
        BYTES_MAX (ClassVar[Optional[int]]): No limit.
    """

    TOOL_ID: ClassVar[str] = "codex"
    PATH: ClassVar[str] = "AGENTS.md"
    BYTES_MAX: ClassVar[Optional[int]] = None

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
