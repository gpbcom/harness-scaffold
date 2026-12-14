from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.module.rule.render.layout.layout import RuleLayout


class GeminiRuleLayout(RuleLayout):
    """Where and how the rules of Gemini CLI are written: in ``GEMINI.md``, with no front matter.

    Attributes:
        TOOL_ID (ClassVar[str]): The ID of the Gemini CLI adapter.
        PATH (ClassVar[str]): The instructions file of the Gemini CLI adapter.
        BYTES_MAX (ClassVar[Optional[int]]): ``None``, the file has no limit.
    """

    TOOL_ID: ClassVar[str] = "gemini"
    PATH: ClassVar[str] = "GEMINI.md"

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
