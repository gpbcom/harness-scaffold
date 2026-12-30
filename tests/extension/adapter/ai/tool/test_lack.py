from __future__ import annotations

# Standard library imports
import logging
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.lack.lack import Lack
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.enums import ReasoningLevel
from tests.extension.adapter.ai.tool.catalog_ai_tool import CatalogAiTool

REASONING_LACK = Lack(
    capability=AdapterCapability.REASONING_LEVELS,
    replacement="The tier's model alone, with the provider's default reasoning.",
    message="Catalog Tool has no setting for a reasoning level, so the level is ignored.",
)
TURN_LACK = Lack(
    capability=AdapterCapability.TURN_LIMIT,
    replacement="The engine's time limit, the timeout_s of the request, stands in for the turns.",
    message="Catalog Tool has no turn limit, so the engine's time limit stands in for it.",
)


class TestLack:
    DESKTOP: ClassVar[List[str]] = ["plugin-bundle", "mcp-client", "notify", "scheduled-run", "conversation"]

    def _neither_level_nor_turns_nor_desktop(self) -> FrozenSet[AdapterCapability]:
        return frozenset(
            capability
            for capability in AdapterCapability
            if capability.value not in [*self.DESKTOP, "reasoning-levels", "turn-limit"]
        )

    def _request(
        self, tmp_path: Path, reasoning: Optional[ReasoningLevel] = None, max_turns: Optional[int] = None
    ) -> AgentRequest:
        return AgentRequest(
            task_id="K04",
            tier=AgentTier.MID,
            prompt="Do the work.",
            worktree=str(tmp_path),
            timeout_s=60,
            reasoning=reasoning,
            max_turns=max_turns,
        )

    def test_an_adapter_with_every_capability_has_no_derived_lack(self) -> None:
        assert CatalogAiTool().lacks() == []

    def test_the_lacks_of_the_two_missing_capabilities_are_appended_in_order(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(CatalogAiTool, "CAPABILITIES", self._neither_level_nor_turns_nor_desktop())

        lacks = CatalogAiTool().lacks()

        assert lacks[:-5] == [REASONING_LACK, TURN_LACK]
        assert [lack.capability.value for lack in lacks[-5:]] == self.DESKTOP

    def test_a_lack_row_of_the_adapter_is_not_doubled(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(CatalogAiTool, "CAPABILITIES", self._neither_level_nor_turns_nor_desktop())
        monkeypatch.setattr(
            CatalogAiTool, "LACKS", ((AdapterCapability.REASONING_LEVELS, "Its own replacement.", "Its own message."),)
        )

        lacks = CatalogAiTool().lacks()

        assert [lack.capability.value for lack in lacks[-5:]] == self.DESKTOP
        assert lacks[:-5] == [
            Lack(
                capability=AdapterCapability.REASONING_LEVELS,
                replacement="Its own replacement.",
                message="Its own message.",
            ),
            TURN_LACK,
        ]

    def test_the_derived_lacks_leave_no_capability_gap(self, monkeypatch: pytest.MonkeyPatch) -> None:
        capabilities = frozenset(AdapterCapability) - {AdapterCapability.REASONING_LEVELS, AdapterCapability.TURN_LIMIT}
        monkeypatch.setattr(CatalogAiTool, "CAPABILITIES", capabilities)

        assert CatalogAiTool().capability_gaps() == []

    def test_a_request_without_reasoning_or_turns_meets_no_lack(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        capabilities = frozenset(AdapterCapability) - {AdapterCapability.REASONING_LEVELS, AdapterCapability.TURN_LIMIT}
        monkeypatch.setattr(CatalogAiTool, "CAPABILITIES", capabilities)

        assert CatalogAiTool().lacks_for(self._request(tmp_path)) == []

    def test_a_request_the_adapter_can_serve_meets_no_lack(self, tmp_path: Path) -> None:
        request = self._request(tmp_path, ReasoningLevel.HIGH, 5)

        assert CatalogAiTool().lacks_for(request) == []

    def test_a_level_the_catalogue_cannot_pass_is_a_logged_reasoning_lack(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        monkeypatch.setattr(CatalogAiTool, "CATALOG_PROVIDER", "cursor")
        caplog.set_level(logging.WARNING)

        lacks = CatalogAiTool().lacks_for(self._request(tmp_path, ReasoningLevel.LOW))

        assert lacks == [REASONING_LACK]
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_level_without_the_capability_is_a_logged_reasoning_lack(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        monkeypatch.setattr(
            CatalogAiTool, "CAPABILITIES", frozenset(AdapterCapability) - {AdapterCapability.REASONING_LEVELS}
        )
        caplog.set_level(logging.WARNING)

        lacks = CatalogAiTool().lacks_for(self._request(tmp_path, ReasoningLevel.HIGH))

        assert lacks == [REASONING_LACK]
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_turn_limit_without_the_capability_is_a_logged_lack_that_names_the_time_limit(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        monkeypatch.setattr(
            CatalogAiTool, "CAPABILITIES", frozenset(AdapterCapability) - {AdapterCapability.TURN_LIMIT}
        )
        caplog.set_level(logging.WARNING)

        lacks = CatalogAiTool().lacks_for(self._request(tmp_path, max_turns=5))

        assert lacks == [TURN_LACK]
        assert "timeout_s" in lacks[0].replacement
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_both_lacks_come_reasoning_first(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        capabilities = frozenset(AdapterCapability) - {AdapterCapability.REASONING_LEVELS, AdapterCapability.TURN_LIMIT}
        monkeypatch.setattr(CatalogAiTool, "CAPABILITIES", capabilities)

        lacks = CatalogAiTool().lacks_for(self._request(tmp_path, ReasoningLevel.MEDIUM, 3))

        assert lacks == [REASONING_LACK, TURN_LACK]
