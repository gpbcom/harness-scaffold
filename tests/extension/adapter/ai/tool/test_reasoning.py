from __future__ import annotations

# Standard library imports
import logging
import sys
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.enums import ReasoningKind, ReasoningLevel
from hscaffold.model.extension.catalog.setting.setting import ReasoningSetting
from tests.extension.adapter.ai.tool.catalog_ai_tool import CatalogAiTool


class TestReasoning:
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

    @pytest.mark.parametrize("level", list(ReasoningLevel))
    def test_each_level_gives_the_providers_effort_setting(self, level: ReasoningLevel) -> None:
        assert CatalogAiTool().setting_for_reasoning(level) == ReasoningSetting(
            level=level, kind=ReasoningKind.EFFORT, value=level.value
        )

    @pytest.mark.parametrize("provider", ["cursor", None])
    def test_a_catalogue_with_no_reasoning_gives_no_setting_and_a_warning(
        self, provider: Optional[str], monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
    ) -> None:
        monkeypatch.setattr(CatalogAiTool, "CATALOG_PROVIDER", provider)
        caplog.set_level(logging.WARNING)

        assert CatalogAiTool().setting_for_reasoning(ReasoningLevel.HIGH) is None
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_the_arguments_of_the_reasoning_and_the_turns_appear_with_their_values(self, tmp_path: Path) -> None:
        request = self._request(tmp_path, ReasoningLevel.HIGH, 7)

        command = CatalogAiTool(sys.executable).headless_command(request)

        assert command.arguments == [sys.executable, "--model", "sonnet", "--effort", "high", "--max-turns", "7"]

    def test_a_request_without_reasoning_or_turns_has_no_extra_arguments(self, tmp_path: Path) -> None:
        command = CatalogAiTool(sys.executable).headless_command(self._request(tmp_path))

        assert command.arguments == [sys.executable, "--model", "sonnet"]

    @pytest.mark.parametrize(
        ("missing", "expected_tail"),
        [
            (AdapterCapability.REASONING_LEVELS, ["--max-turns", "7"]),
            (AdapterCapability.TURN_LIMIT, ["--effort", "low"]),
        ],
    )
    def test_a_capability_that_is_not_declared_passes_no_arguments(
        self, missing: AdapterCapability, expected_tail: List[str], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(CatalogAiTool, "CAPABILITIES", frozenset(AdapterCapability) - {missing})
        request = self._request(tmp_path, ReasoningLevel.LOW, 7)

        command = CatalogAiTool(sys.executable).headless_command(request)

        assert command.arguments == [sys.executable, "--model", "sonnet", *expected_tail]

    def test_a_level_the_catalogue_cannot_set_passes_no_arguments(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setattr(CatalogAiTool, "CATALOG_PROVIDER", "cursor")

        command = CatalogAiTool(sys.executable).headless_command(self._request(tmp_path, ReasoningLevel.LOW))

        assert command.arguments == [sys.executable, "--model", "default"]
