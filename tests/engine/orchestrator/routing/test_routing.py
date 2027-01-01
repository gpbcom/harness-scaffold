from __future__ import annotations

# Standard library imports
from typing import Callable, Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.routing.exception import SERoutingToolMissingError
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.routing.route.route import AgentRoute
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class TestAgentRouting:
    @pytest.mark.parametrize("with_orchestrator", [False, True])
    def test_with_no_routing_every_kind_runs_on_the_first_tool(
        self,
        config_of: Callable[..., HarnessConfig],
        adapters: Dict[str, AiToolAdapter],
        with_orchestrator: bool,
    ) -> None:
        routing = AgentRouting(config_of(with_orchestrator=with_orchestrator), adapters=adapters)

        assert not routing.is_routed()
        assert routing.default_tool() == "gemini"
        assert routing.default_adapter() is adapters["gemini"]
        assert routing.routes() == [AgentRoute(kind=kind, tool="gemini") for kind in AgentKind]
        for kind in AgentKind:
            assert routing.tool_for(kind) == "gemini"
            assert routing.adapter_for(kind) is adapters["gemini"]

    def test_a_partial_routing_leaves_the_other_kinds_on_the_first_tool(
        self, config_of: Callable[..., HarnessConfig], adapters: Dict[str, AiToolAdapter]
    ) -> None:
        routing = AgentRouting(config_of({"reviewer": "codex"}), adapters=adapters)

        assert routing.is_routed()
        assert routing.default_tool() == "gemini"
        assert routing.routes() == [
            AgentRoute(kind=kind, tool="codex" if kind == AgentKind.REVIEWER else "gemini") for kind in AgentKind
        ]
        assert routing.adapter_for(AgentKind.REVIEWER) is adapters["codex"]
        assert routing.adapter_for(AgentKind.IMPLEMENTER) is adapters["gemini"]

    @pytest.mark.parametrize(
        ("kind", "model"),
        [
            (AgentKind.REVIEWER, "second-big"),
            (AgentKind.IMPLEMENTER, "first-mid"),
            (AgentKind.DOC_WRITER, "first-small"),
            (AgentKind.PLANNER, "first-big"),
        ],
    )
    def test_the_model_of_a_kind_is_the_routed_tool_s_model_of_its_tier(
        self,
        config_of: Callable[..., HarnessConfig],
        adapters: Dict[str, AiToolAdapter],
        kind: AgentKind,
        model: str,
    ) -> None:
        routing = AgentRouting(config_of({"reviewer": "codex"}), adapters=adapters)

        assert routing.adapter_for(kind).model_for_tier(AgentRunRequestBuilder().tier_for(kind)) == model

    @pytest.mark.parametrize(
        ("kind", "provider"), [(AgentKind.REVIEWER, "second-provider"), (AgentKind.IMPLEMENTER, "first-tool")]
    )
    def test_the_provider_of_a_kind_is_its_catalogue_s_or_else_the_adapter_s_id(
        self,
        config_of: Callable[..., HarnessConfig],
        adapters: Dict[str, AiToolAdapter],
        kind: AgentKind,
        provider: str,
    ) -> None:
        routing = AgentRouting(config_of({"reviewer": "codex"}), adapters=adapters)

        assert routing.provider_for(kind) == provider

    @pytest.mark.parametrize("tools", [["gemini", "codex"], ["codex", "gemini"]])
    def test_the_tool_names_keep_the_order_of_ai_tools(
        self, config_of: Callable[..., HarnessConfig], adapters: Dict[str, AiToolAdapter], tools: List[str]
    ) -> None:
        routing = AgentRouting(config_of(tools=tools), adapters=adapters)

        assert routing.tool_names() == tools
        assert routing.default_tool() == tools[0]

    def test_without_given_adapters_the_tools_of_ai_tools_are_loaded(
        self, config_of: Callable[..., HarnessConfig]
    ) -> None:
        routing = AgentRouting(config_of({"reviewer": "codex"}))

        assert routing.adapter_for(AgentKind.REVIEWER).ID == "codex"
        assert routing.adapter_for(AgentKind.IMPLEMENTER).ID == "gemini"

    def test_with_no_ai_tool_there_is_no_default_tool(self, config_of: Callable[..., HarnessConfig]) -> None:
        routing = AgentRouting(config_of(tools=()), adapters={})

        assert routing.tool_names() == []
        with pytest.raises(SERoutingToolMissingError):
            routing.default_tool()
        with pytest.raises(SERoutingToolMissingError):
            routing.tool_for(AgentKind.IMPLEMENTER)
        with pytest.raises(SERoutingToolMissingError):
            routing.routes()
        with pytest.raises(SERoutingToolMissingError):
            routing.default_adapter()

    def test_a_tool_with_no_adapter_is_refused(
        self, config_of: Callable[..., HarnessConfig], adapters: Dict[str, AiToolAdapter]
    ) -> None:
        routing = AgentRouting(config_of({"reviewer": "codex"}), adapters={"gemini": adapters["gemini"]})

        with pytest.raises(SERoutingToolMissingError):
            routing.adapter_for(AgentKind.REVIEWER)

    def test_the_configuration_is_never_changed(
        self, config_of: Callable[..., HarnessConfig], adapters: Dict[str, AiToolAdapter]
    ) -> None:
        config = config_of({"reviewer": "codex"})
        before = config.model_copy(deep=True)
        routing = AgentRouting(config, adapters=adapters)

        routing.is_routed()
        routing.tool_names()
        routing.routes()
        routing.default_adapter()
        for kind in AgentKind:
            routing.adapter_for(kind)
            routing.provider_for(kind)

        assert config == before
        assert config.orchestrator is not None
        assert {entry.key: entry.value for entry in config.orchestrator.routing or []} == {"reviewer": "codex"}
