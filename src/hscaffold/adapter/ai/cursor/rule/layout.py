from __future__ import annotations

# Standard library imports
from typing import ClassVar

# First-party imports
from hscaffold.module.rule.render.layout.layout import RuleLayout


class CursorRuleLayout(RuleLayout):
    """Where and how the rules of Cursor are written, in an always-applied rule file.

    Attributes:
        TOOL_ID (ClassVar[str]): The ID of the Cursor adapter.
        PATH (ClassVar[str]): ``.cursor/rules/index.mdc``.
        BYTES_MAX (ClassVar[Optional[int]]): ``None``, Cursor sets no limit.
        FRONT_MATTER (ClassVar[str]): The front matter that makes the rule file always applied.
        START_MARKER (ClassVar[str]): The line opening the span the engine owns.
        END_MARKER (ClassVar[str]): The line closing the span the engine owns.
        logger (Logger): The logger of the class.

    Notes:
        - Always-applied rules count toward the budget (BR-F7-04).
    """

    TOOL_ID: ClassVar[str] = "cursor"
    PATH: ClassVar[str] = ".cursor/rules/index.mdc"
    FRONT_MATTER: ClassVar[str] = (
        "---\ndescription: The rules of this project, rendered by hscaffold.\nalwaysApply: true\n---\n\n"
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _frame(self, block: str) -> str:
        """Build the whole text of a new file holding only the block.

        Args:
            block (str): The block of rules.

        Returns:
            str: The front matter followed by the block.
        """
        return self.FRONT_MATTER + block
