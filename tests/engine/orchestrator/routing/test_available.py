from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.routing.exception import (
    SERoutingToolMissingError,
    SERoutingToolUnavailableError,
)
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from tests.engine.orchestrator.routing.tool.first import StandInFirstTool
from tests.engine.orchestrator.routing.tool.second import StandInSecondTool


class TestAgentRoutingAvailability:
    @pytest.mark.parametrize(
        ("installed", "headless", "reason"),
        [(False, True, "which is not installed."), (True, False, "which has no headless mode.")],
    )
    def test_an_unusable_routed_tool_is_refused_with_its_kind_and_tool(
        self, config_of: Callable[..., HarnessConfig], installed: bool, headless: bool, reason: str
    ) -> None:
        adapters = {"gemini": StandInFirstTool(), "codex": StandInSecondTool(installed, headless)}
        routing = AgentRouting(config_of({"reviewer": "codex"}), adapters=adapters)

        with pytest.raises(SERoutingToolUnavailableError) as raised:
            asyncio.run(routing.check_available([AgentKind.IMPLEMENTER, AgentKind.REVIEWER]))

        assert raised.value.kind == "reviewer"
        assert raised.value.tool == "codex"
        assert raised.value.cause == f"The reviewer agent is routed to codex, {reason}"
        assert (
            raised.value.action
            == "Install codex, or route reviewer to another tool of ai-tools in orchestrator.routing."
        )

    def test_the_first_kind_of_an_unusable_tool_is_the_one_named(self, config_of: Callable[..., HarnessConfig]) -> None:
        adapters = {"gemini": StandInFirstTool(), "codex": StandInSecondTool(installed=False)}
        routing = AgentRouting(config_of({"planner": "codex", "reviewer": "codex"}), adapters=adapters)

        with pytest.raises(SERoutingToolUnavailableError) as raised:
            asyncio.run(routing.check_available([AgentKind.REVIEWER, AgentKind.PLANNER]))

        assert raised.value.kind == "reviewer"

    def test_a_tool_no_asked_kind_runs_on_is_not_checked(self, config_of: Callable[..., HarnessConfig]) -> None:
        first = StandInFirstTool()
        second = StandInSecondTool(installed=False)
        routing = AgentRouting(config_of({"reviewer": "codex"}), adapters={"gemini": first, "codex": second})

        asyncio.run(routing.check_available([AgentKind.IMPLEMENTER]))

        assert (first.checks, second.checks) == (1, 0)

    def test_each_distinct_tool_is_checked_once(self, config_of: Callable[..., HarnessConfig]) -> None:
        first = StandInFirstTool()
        second = StandInSecondTool()
        routing = AgentRouting(
            config_of({"planner": "codex", "reviewer": "codex"}), adapters={"gemini": first, "codex": second}
        )

        asyncio.run(
            routing.check_available(
                [AgentKind.IMPLEMENTER, AgentKind.REVIEWER, AgentKind.TEST_WRITER, AgentKind.PLANNER]
            )
        )

        assert (first.checks, second.checks) == (1, 1)

    def test_a_routed_tool_with_no_adapter_is_refused(self, config_of: Callable[..., HarnessConfig]) -> None:
        routing = AgentRouting(config_of({"reviewer": "codex"}), adapters={"gemini": StandInFirstTool()})

        with pytest.raises(SERoutingToolMissingError):
            asyncio.run(routing.check_available([AgentKind.REVIEWER]))
