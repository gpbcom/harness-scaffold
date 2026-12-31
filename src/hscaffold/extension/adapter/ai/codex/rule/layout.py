from __future__ import annotations

# Standard library imports
from typing import ClassVar, Optional

# First-party imports
from hscaffold.extension.adapter.ai.layout import RuleLayout


class CodexRuleLayout(RuleLayout):
    """Where and how the rules of Codex are written: in its ``AGENTS.md``.

    Attributes:
        TOOL_ID (ClassVar[str]): The ID of the Codex adapter, written here to avoid a circular import.
        PATH (ClassVar[str]): The instructions file of Codex.
        BYTES_MAX (ClassVar[Optional[int]]): No limit: the rules are never cut to the cap, the budget refuses instead.
        SESSION_CAP_BYTES (ClassVar[Optional[int]]): The 32 KiB of Codex's ``project_doc_max_bytes``, the most it
            loads at a session start (REQ-T13-13, BR-F7-02).

    Notes:
        - The value of ``SESSION_CAP_BYTES`` is proposed until checked against the vendor's page (TKT-8).
    """

    TOOL_ID: ClassVar[str] = "codex"
    PATH: ClassVar[str] = "AGENTS.md"
    BYTES_MAX: ClassVar[Optional[int]] = None
    SESSION_CAP_BYTES: ClassVar[Optional[int]] = 32768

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
