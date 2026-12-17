from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.catalog.enums import ReasoningKind, ReasoningLevel


class TestReasoning:
    @pytest.mark.parametrize("position", [0, 1, 2])
    def test_a_level_gives_the_setting_of_the_provider(
        self, adapter: AiToolAdapter, adapter_case: Dict[str, str], position: int
    ) -> None:
        level = list(ReasoningLevel)[position]
        setting = adapter.setting_for_reasoning(level)

        if adapter_case["id"] == "cursor":
            assert setting is None
        else:
            assert setting is not None
            assert setting.level == level
            assert setting.kind == ReasoningKind(adapter_case["kind"])
            assert setting.value == adapter_case["values"].split(",")[position]

    def test_the_levels_are_low_medium_and_high_in_that_order(self) -> None:
        assert [level.value for level in ReasoningLevel] == ["low", "medium", "high"]

    def test_cursor_gives_none_for_every_level(self, adapter: AiToolAdapter, adapter_case: Dict[str, str]) -> None:
        if adapter_case["id"] != "cursor":
            pytest.skip("Only Cursor has no reasoning setting.")

        assert [adapter.setting_for_reasoning(level) for level in ReasoningLevel] == [None, None, None]
