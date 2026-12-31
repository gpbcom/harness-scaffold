from __future__ import annotations

# Standard library imports
from typing import Type

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from tests.contract.ai.desktop.gap_tool import GapAiTool
from tests.contract.ai.desktop.helpers import desktop_failures


class TestDesktopContract:
    def test_no_desktop_capability_is_silently_missing(self, adapter_class: Type[AiToolAdapter]) -> None:
        assert desktop_failures(adapter_class()) == []

    def test_every_desktop_lack_names_a_replacement(self, adapter_class: Type[AiToolAdapter]) -> None:
        adapter = adapter_class()
        replacements = {lack.capability: lack.replacement for lack in adapter.lacks()}

        for capability in adapter.desktop_profile().lacking():
            assert replacements[capability].strip()

    def test_an_adapter_that_reports_nothing_fails_naming_itself_and_each_capability(self) -> None:
        failures = desktop_failures(GapAiTool())

        assert sorted(failures) == [
            "gap-tool: conversation",
            "gap-tool: mcp-client",
            "gap-tool: notify",
            "gap-tool: plugin-bundle",
            "gap-tool: scheduled-run",
        ]
