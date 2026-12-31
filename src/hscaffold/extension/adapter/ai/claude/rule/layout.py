from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# First-party imports
from hscaffold.extension.adapter.ai.layout import RuleLayout


class ClaudeCodeRuleLayout(RuleLayout):
    """Where and how the rules of Claude Code are written.

    Attributes:
        TOOL_ID (ClassVar[str]): The ID of the Claude Code adapter.
        PATH (ClassVar[str]): The rule index, which Claude Code loads with ``CLAUDE.md``.
        BYTES_MAX (ClassVar[Optional[int]]): No limit.
        INSTRUCTION_LINES_MAX (ClassVar[Optional[int]]): 200, from Claude Code's advice to keep instruction files
            under 200 lines (REQ-T13-13, BR-F7-02).
    """

    TOOL_ID: ClassVar[str] = "claude-code"
    PATH: ClassVar[str] = ".claude/rules/index.md"
    BYTES_MAX: ClassVar[Optional[int]] = None
    INSTRUCTION_LINES_MAX: ClassVar[Optional[int]] = 200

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
