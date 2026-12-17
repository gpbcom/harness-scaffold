from __future__ import annotations

from typing import ClassVar, Optional

from hscaffold.extension.adapter.ai.layout import RuleLayout


class StandInRuleLayout(RuleLayout):
    TOOL_ID: ClassVar[str] = "claude-code"
    PATH: ClassVar[str] = "RULES.md"
    BYTES_MAX: ClassVar[Optional[int]] = None

    def _frame(self, block: str) -> str:
        return block
