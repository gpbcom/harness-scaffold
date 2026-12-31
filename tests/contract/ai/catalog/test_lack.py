from __future__ import annotations

# Standard library imports
from typing import Callable, ClassVar, Dict, List, Optional

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.enums import ReasoningLevel

Builder = Callable[[AgentTier, Optional[ReasoningLevel], Optional[int], List[AgentTool]], AgentRequest]


class TestLack:
    DESKTOP_DEFAULT: ClassVar[List[str]] = ["plugin-bundle", "mcp-client", "notify", "scheduled-run", "conversation"]
    DESKTOP_LACKS: ClassVar[Dict[str, List[str]]] = {
        "claude-code": ["scheduled-run", "conversation"],
        "codex": ["notify", "scheduled-run", "conversation"],
        "gemini": DESKTOP_DEFAULT,
        "cursor": DESKTOP_DEFAULT,
    }

    def _capabilities(self, adapter: AiToolAdapter, request: AgentRequest) -> List[str]:
        return [lack.capability.value for lack in adapter.lacks_for(request)]

    def test_the_lacks_are_the_expected_capabilities_in_order(
        self, adapter: AiToolAdapter, adapter_case: Dict[str, str]
    ) -> None:
        expected = [item for item in adapter_case["lacks"].split(",") if item]
        expected += self.DESKTOP_LACKS[adapter_case["id"]]

        assert [lack.capability.value for lack in adapter.lacks()] == expected

    def test_no_capability_is_left_without_an_implementation_or_a_replacement(self, adapter: AiToolAdapter) -> None:
        assert adapter.capability_gaps() == []

    def test_a_request_without_the_new_keys_has_no_lack(self, adapter: AiToolAdapter, request_builder: Builder) -> None:
        assert adapter.lacks_for(request_builder(AgentTier.MID, None, None, [AgentTool.READ])) == []

    def test_a_level_is_a_lack_where_the_tool_has_no_setting_for_it(
        self, adapter: AiToolAdapter, adapter_case: Dict[str, str], request_builder: Builder
    ) -> None:
        request = request_builder(AgentTier.MID, ReasoningLevel.HIGH, None, [AgentTool.READ])

        lacks = adapter.lacks_for(request)

        if adapter_case["reasoning-lack"] == "yes":
            assert [lack.capability for lack in lacks] == [AdapterCapability.REASONING_LEVELS]
            assert lacks[0].replacement == "The tier's model alone, with the provider's default reasoning."
            assert lacks[0].message.endswith("has no setting for a reasoning level, so the level is ignored.")
            assert type(adapter).DISPLAY_NAME in lacks[0].message
        else:
            assert lacks == []

    def test_a_turn_limit_is_a_lack_where_the_tool_has_none(
        self, adapter: AiToolAdapter, adapter_case: Dict[str, str], request_builder: Builder
    ) -> None:
        request = request_builder(AgentTier.MID, None, 5, [AgentTool.READ])

        lacks = adapter.lacks_for(request)

        if adapter_case["turn-lack"] == "yes":
            assert [lack.capability for lack in lacks] == [AdapterCapability.TURN_LIMIT]
            assert "timeout_s" in lacks[0].replacement
            assert lacks[0].replacement == (
                "The engine's time limit, the timeout_s of the request, stands in for the turns."
            )
            assert lacks[0].message.endswith("has no turn limit, so the engine's time limit stands in for it.")
        else:
            assert lacks == []

    def test_both_asked_report_the_level_first_then_the_turns(
        self, adapter: AiToolAdapter, adapter_case: Dict[str, str], request_builder: Builder
    ) -> None:
        request = request_builder(AgentTier.MID, ReasoningLevel.LOW, 5, [AgentTool.READ])
        expected = []
        if adapter_case["reasoning-lack"] == "yes":
            expected.append("reasoning-levels")
        if adapter_case["turn-lack"] == "yes":
            expected.append("turn-limit")

        assert self._capabilities(adapter, request) == expected
