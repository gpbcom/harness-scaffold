from __future__ import annotations

# Standard library imports
from typing import Callable, ClassVar, Dict, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.routing.route.route import AgentRoute
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind


class TestRoleKindRouting:
    NEW_KINDS: ClassVar[Tuple[AgentKind, ...]] = (
        AgentKind.SCREEN_DRAWER,
        AgentKind.MOCKUP_DRAWER,
        AgentKind.SPEC_WRITER,
        AgentKind.SPEC_REVIEWER,
        AgentKind.SPEC_JUDGE,
        AgentKind.DATA_MODELLER,
        AgentKind.INTERVIEWER,
        AgentKind.PERSONA_WRITER,
        AgentKind.SCENARIO_WRITER,
        AgentKind.QA_TRIAGER,
        AgentKind.CONVENTION_ANALYST,
    )

    def test_a_role_kind_routed_to_another_tool_takes_its_model_of_the_kind_s_tier(
        self, config_of: Callable[..., HarnessConfig], adapters: Dict[str, AiToolAdapter]
    ) -> None:
        routing = AgentRouting(config_of({"spec-judge": "codex"}), adapters=adapters)

        adapter = routing.adapter_for(AgentKind.SPEC_JUDGE)
        tier = AgentRunRequestBuilder().tier_for(AgentKind.SPEC_JUDGE)

        assert routing.tool_for(AgentKind.SPEC_JUDGE) == "codex"
        assert adapter is adapters["codex"]
        assert routing.provider_for(AgentKind.SPEC_JUDGE) == "second-provider"
        assert adapter.model_for_tier(tier) == "second-small"

    def test_routing_one_role_kind_leaves_every_other_kind_on_the_first_tool(
        self, config_of: Callable[..., HarnessConfig], adapters: Dict[str, AiToolAdapter]
    ) -> None:
        routing = AgentRouting(config_of({"spec-judge": "codex"}), adapters=adapters)

        assert AgentRoute(kind=AgentKind.SPEC_JUDGE, tool="codex") in routing.routes()
        assert routing.routes() == [
            AgentRoute(kind=kind, tool="codex" if kind == AgentKind.SPEC_JUDGE else "gemini") for kind in AgentKind
        ]

    @pytest.mark.parametrize("kind", NEW_KINDS)
    def test_every_role_kind_can_be_routed_to_another_tool(
        self,
        config_of: Callable[..., HarnessConfig],
        adapters: Dict[str, AiToolAdapter],
        kind: AgentKind,
    ) -> None:
        routing = AgentRouting(config_of({kind.value: "codex"}), adapters=adapters)

        assert routing.tool_for(kind) == "codex"
        assert routing.adapter_for(kind) is adapters["codex"]
        assert AgentRoute(kind=kind, tool="codex") in routing.routes()

    @pytest.mark.parametrize("kind", NEW_KINDS)
    def test_with_no_routing_every_role_kind_runs_on_the_first_tool(
        self,
        config_of: Callable[..., HarnessConfig],
        adapters: Dict[str, AiToolAdapter],
        kind: AgentKind,
    ) -> None:
        routing = AgentRouting(config_of(), adapters=adapters)

        assert routing.tool_for(kind) == "gemini"
        assert routing.adapter_for(kind) is adapters["gemini"]
        assert AgentRoute(kind=kind, tool="gemini") in routing.routes()

    @pytest.mark.parametrize("kind", NEW_KINDS)
    def test_no_role_kind_brings_a_new_agent_definition(self, kind: AgentKind) -> None:
        folders = list(AppConfigFile().templates("adapter", "ai").rglob("agents"))
        definitions = [path.name.split(".")[0] for folder in folders for path in folder.rglob("*")]

        assert definitions
        assert kind.value not in ClaudeCodeAdapter.AGENT_NAMES
        assert kind.value not in definitions
