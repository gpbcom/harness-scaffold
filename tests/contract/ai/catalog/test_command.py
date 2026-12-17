from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.enums import ReasoningLevel

Builder = Callable[[AgentTier, Optional[ReasoningLevel], Optional[int], List[AgentTool]], AgentRequest]


class TestCommand:
    READ_ONLY = [AgentTool.READ, AgentTool.SEARCH]
    EDITING = list(AgentTool)
    MARKERS = ("--effort", "--max-turns", "model_reasoning_effort")

    def _expected(
        self,
        adapter: AiToolAdapter,
        adapter_case: Dict[str, str],
        build: Builder,
        tier: AgentTier,
        level: ReasoningLevel,
        tools: List[AgentTool],
        max_turns: Optional[int],
    ) -> List[str]:
        base = adapter.headless_command(build(tier, None, None, tools)).arguments
        extra: List[str] = []
        setting = adapter.setting_for_reasoning(level)
        if setting is not None and adapter_case["reasoning-arguments"]:
            extra += [part.replace("{value}", setting.value) for part in adapter_case["reasoning-arguments"].split()]
        if max_turns is not None and adapter_case["turn-arguments"]:
            extra += [part.replace("{value}", str(max_turns)) for part in adapter_case["turn-arguments"].split()]
        if not adapter_case["insert-before"]:
            return list(base)
        index = len(base) - 1 if adapter_case["insert-before"] == "-" else base.index(adapter_case["insert-before"])
        return list(base[:index]) + extra + list(base[index:])

    @pytest.mark.parametrize("tools", [READ_ONLY, EDITING], ids=["read-only", "editing"])
    @pytest.mark.parametrize("level", list(ReasoningLevel))
    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_the_command_is_built_for_every_tier_and_level(
        self,
        adapter: AiToolAdapter,
        adapter_case: Dict[str, str],
        stand_in_executable: str,
        request_builder: Builder,
        tier: AgentTier,
        level: ReasoningLevel,
        tools: List[AgentTool],
    ) -> None:
        command = adapter.headless_command(request_builder(tier, level, None, tools))

        assert command.arguments[0] == stand_in_executable
        assert Path(command.arguments[0]).exists()
        assert command.arguments == self._expected(adapter, adapter_case, request_builder, tier, level, tools, None)
        setting = adapter.setting_for_reasoning(level)
        if adapter_case["reasoning-arguments"]:
            assert setting is not None
            assert setting.value in " ".join(command.arguments)

    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_a_turn_limit_goes_where_the_tool_takes_it(
        self, adapter: AiToolAdapter, adapter_case: Dict[str, str], request_builder: Builder, tier: AgentTier
    ) -> None:
        command = adapter.headless_command(request_builder(tier, ReasoningLevel.HIGH, 7, self.EDITING))

        expected = self._expected(adapter, adapter_case, request_builder, tier, ReasoningLevel.HIGH, self.EDITING, 7)
        assert command.arguments == expected
        if adapter_case["id"] == "claude-code":
            assert command.arguments[command.arguments.index("--max-turns") + 1] == "7"
        else:
            assert "--max-turns" not in command.arguments

    @pytest.mark.parametrize("tools", [READ_ONLY, EDITING], ids=["read-only", "editing"])
    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_a_request_without_the_new_keys_builds_todays_command(
        self, adapter: AiToolAdapter, request_builder: Builder, tier: AgentTier, tools: List[AgentTool]
    ) -> None:
        command = adapter.headless_command(request_builder(tier, None, None, tools))

        for argument in command.arguments:
            for marker in self.MARKERS:
                assert marker not in argument
        assert adapter.model_for_tier(tier) in command.arguments or "--model" not in command.arguments
