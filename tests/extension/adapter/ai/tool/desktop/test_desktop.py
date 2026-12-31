from __future__ import annotations

# Standard library imports
import logging
from typing import ClassVar, FrozenSet, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from tests.extension.adapter.ai.tool.catalog_ai_tool import CatalogAiTool


class TestDesktopProfile:
    FIVE: ClassVar[List[str]] = ["plugin-bundle", "mcp-client", "notify", "scheduled-run", "conversation"]

    def _without_desktop(self, *kept: str) -> FrozenSet[AdapterCapability]:
        return frozenset(
            capability for capability in AdapterCapability if capability.value not in self.FIVE or capability in kept
        )

    def test_the_default_profile_lacks_the_five_capabilities_in_order_and_has_none(self) -> None:
        profile = CatalogAiTool().desktop_profile()

        assert [lack.capability.value for lack in profile.lacks] == self.FIVE
        assert profile.has() == []

    def test_every_default_message_says_not_documented_and_names_the_tool(self) -> None:
        lacks = CatalogAiTool().desktop_profile().lacks

        assert len(lacks) == len(self.FIVE)
        assert all("not documented" in lack.message for lack in lacks)
        assert all("Catalog Tool" in lack.message for lack in lacks)
        assert all("{name}" not in lack.message for lack in lacks)
        assert all(lack.replacement.strip() for lack in lacks)

    def test_the_five_desktop_lacks_come_last_and_are_logged_as_warnings(
        self, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        monkeypatch.setattr(CatalogAiTool, "CAPABILITIES", self._without_desktop() - {AdapterCapability.TURN_LIMIT})
        adapter = CatalogAiTool()
        caplog.set_level(logging.WARNING)

        lacks = adapter.lacks()

        assert [lack.capability.value for lack in lacks] == ["turn-limit", *self.FIVE]
        assert lacks[-5:] == adapter.desktop_profile().lacks
        assert len([record for record in caplog.records if record.levelno == logging.WARNING]) >= len(lacks)

    def test_a_declared_desktop_capability_is_not_reported_as_lacking(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(CatalogAiTool, "CAPABILITIES", self._without_desktop("notify"))

        lacks = CatalogAiTool().lacks()

        assert [lack.capability.value for lack in lacks] == [value for value in self.FIVE if value != "notify"]

    def test_the_default_profile_leaves_no_desktop_gap(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(CatalogAiTool, "CAPABILITIES", self._without_desktop())

        assert CatalogAiTool().desktop_gaps() == []

    def test_a_declared_capability_the_profile_does_not_have_is_a_logged_gap(
        self, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        monkeypatch.setattr(CatalogAiTool, "CAPABILITIES", self._without_desktop("notify"))
        caplog.set_level(logging.WARNING)

        gaps = CatalogAiTool().desktop_gaps()

        assert [gap.value for gap in gaps] == ["notify"]
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_the_desktop_gaps_are_sorted_by_value(self) -> None:
        assert [gap.value for gap in CatalogAiTool().desktop_gaps()] == sorted(self.FIVE)

    def test_a_capability_the_profile_has_and_the_adapter_does_not_declare_is_a_gap(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(CatalogAiTool, "CAPABILITIES", self._without_desktop())
        default = CatalogAiTool().desktop_profile()
        profile = default.model_copy(
            update={
                "notify_event": "Notification",
                "lacks": [lack for lack in default.lacks if lack.capability.value != "notify"],
            }
        )
        monkeypatch.setattr(CatalogAiTool, "desktop_profile", lambda adapter: profile)

        assert [gap.value for gap in CatalogAiTool().desktop_gaps()] == ["notify"]
