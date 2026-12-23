from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.exception import (
    SEAgentRequestInvalidPrompt,
    SEAgentRequestInvalidTaskId,
    SEAgentRequestInvalidTimeout,
)
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.entry.entry import ModelEntry
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog
from tests.engine.orchestrator.run.agent.stand_in_catalog_tool import StandInCatalogToolAdapter

READ_ONLY = [AgentTool.READ, AgentTool.SEARCH]
EDITING = [AgentTool.READ, AgentTool.SEARCH, AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL]
TIER_MODELS = {AgentTier.STRONG: "big-model", AgentTier.MID: "mid-model", AgentTier.LIGHT: "small-model"}
TURN_LIMITS = {AgentTier.STRONG: 40, AgentTier.MID: 25, AgentTier.LIGHT: 10}
CATALOG = ProviderCatalog(
    provider="stand-in",
    version="1",
    tiers=dict(TIER_MODELS),
    models=[ModelEntry(name=TIER_MODELS[tier], turn_limit=TURN_LIMITS[tier]) for tier in AgentTier],
)


class TestAgentRunRequestBuilder:
    @pytest.mark.parametrize(
        ("kind", "tier"),
        [
            (AgentKind.PLANNER, AgentTier.STRONG),
            (AgentKind.REVIEWER, AgentTier.STRONG),
            (AgentKind.EFFICIENCY_ANALYST, AgentTier.STRONG),
            (AgentKind.IMPLEMENTER, AgentTier.MID),
            (AgentKind.TEST_WRITER, AgentTier.MID),
            (AgentKind.FRONTEND_IMPLEMENTER, AgentTier.MID),
            (AgentKind.INTEGRATOR, AgentTier.MID),
            (AgentKind.TICKET_WRITER, AgentTier.MID),
            (AgentKind.EXPLAINER, AgentTier.MID),
            (AgentKind.DOC_WRITER, AgentTier.LIGHT),
            (AgentKind.SCRIBE, AgentTier.LIGHT),
            (AgentKind.VERIFIER, AgentTier.LIGHT),
            (AgentKind.RUNNER, AgentTier.LIGHT),
        ],
    )
    def test_each_agent_kind_runs_on_its_tier(self, kind: AgentKind, tier: AgentTier) -> None:
        assert AgentRunRequestBuilder().tier_for(kind) == tier

    def test_every_agent_kind_has_a_tier(self) -> None:
        builder = AgentRunRequestBuilder()
        for kind in AgentKind:
            assert isinstance(builder.tier_for(kind), AgentTier)

    @pytest.mark.parametrize("kind", [AgentKind.PLANNER, AgentKind.REVIEWER])
    def test_read_only_kinds_get_only_read_and_search(self, kind: AgentKind) -> None:
        tools = AgentRunRequestBuilder().tools_for(kind)
        assert tools == READ_ONLY
        for forbidden in (AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL):
            assert forbidden not in tools

    @pytest.mark.parametrize(
        "kind", [kind for kind in AgentKind if kind not in (AgentKind.PLANNER, AgentKind.REVIEWER)]
    )
    def test_every_other_kind_gets_the_editing_tools(self, kind: AgentKind) -> None:
        assert AgentRunRequestBuilder().tools_for(kind) == EDITING

    def test_each_call_returns_a_new_list(self) -> None:
        builder = AgentRunRequestBuilder()
        first: List[AgentTool] = builder.tools_for(AgentKind.IMPLEMENTER)
        first.clear()
        assert builder.tools_for(AgentKind.IMPLEMENTER) == EDITING
        assert builder.tools_for(AgentKind.PLANNER) is not builder.tools_for(AgentKind.PLANNER)

    def test_build_returns_a_request_with_every_field(self) -> None:
        request = AgentRunRequestBuilder().build("K01", AgentKind.IMPLEMENTER, "Do it.", "/work/tree", 600)
        assert isinstance(request, AgentRequest)
        assert request.task_id == "K01"
        assert request.tier == AgentTier.MID
        assert request.tools == EDITING
        assert request.prompt == "Do it."
        assert request.worktree == "/work/tree"
        assert request.timeout_s == 600

    def test_a_planner_request_is_strong_and_read_only(self) -> None:
        request = AgentRunRequestBuilder().build("K02", AgentKind.PLANNER, "Plan it.", "/work/tree", 60)
        assert request.tier == AgentTier.STRONG
        assert request.tools == READ_ONLY

    def test_build_refuses_an_empty_prompt(self) -> None:
        with pytest.raises(SEAgentRequestInvalidPrompt):
            AgentRunRequestBuilder().build("K01", AgentKind.IMPLEMENTER, "", "/work/tree", 600)

    def test_build_refuses_a_zero_timeout(self) -> None:
        with pytest.raises(SEAgentRequestInvalidTimeout):
            AgentRunRequestBuilder().build("K01", AgentKind.IMPLEMENTER, "Do it.", "/work/tree", 0)

    def test_build_refuses_an_empty_task_id(self) -> None:
        with pytest.raises(SEAgentRequestInvalidTaskId):
            AgentRunRequestBuilder().build("", AgentKind.IMPLEMENTER, "Do it.", "/work/tree", 600)

    @pytest.mark.parametrize("kind", list(AgentKind))
    def test_every_agent_kind_is_told_the_turn_limit_of_its_setting(self, kind: AgentKind) -> None:
        builder = AgentRunRequestBuilder()
        request = builder.build("K01", kind, "Do it.", "/work/tree", 600, max_turns=17)
        assert request.max_turns == 17
        assert request.prompt.startswith("Do it.")
        assert request.prompt.endswith(builder.TURN_LIMIT_LINE.format(max_turns=request.max_turns))

    def test_build_without_a_turn_limit_leaves_the_prompt_as_given(self) -> None:
        request = AgentRunRequestBuilder().build("K01", AgentKind.IMPLEMENTER, "Do it.", "/work/tree", 600)
        assert request.prompt == "Do it."
        assert request.max_turns is None

    def test_an_instruction_without_a_turn_limit_is_the_prompt(self) -> None:
        assert AgentRunRequestBuilder().instruction("Do it.\n", None) == "Do it.\n"

    def test_an_instruction_with_a_turn_limit_ends_with_the_line_naming_it(self) -> None:
        builder = AgentRunRequestBuilder()
        instruction = builder.instruction("Do it.\n", 12)
        assert instruction == "Do it.\n\n" + builder.TURN_LIMIT_LINE.format(max_turns=12)
        assert instruction.endswith("Turn limit: 12 turns. Give your answer before you reach it.")

    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_the_turn_limit_is_that_of_the_catalogue_entry_of_the_tiers_model(self, tier: AgentTier) -> None:
        adapter = StandInCatalogToolAdapter(CATALOG)
        assert AgentRunRequestBuilder().turn_limit(adapter, tier) == TURN_LIMITS[tier]

    def test_an_adapter_without_a_catalogue_has_no_turn_limit(self) -> None:
        adapter = StandInCatalogToolAdapter(None)
        assert AgentRunRequestBuilder().turn_limit(adapter, AgentTier.MID) is None

    @pytest.mark.parametrize("tier", list(AgentTier))
    def test_a_model_whose_limit_is_not_known_has_no_turn_limit(self, tier: AgentTier) -> None:
        adapter = ClaudeCodeAdapter()
        assert adapter.catalog() is not None
        assert AgentRunRequestBuilder().turn_limit(adapter, tier) is None

    def test_a_model_without_a_catalogue_entry_has_no_turn_limit(self) -> None:
        adapter = StandInCatalogToolAdapter(CATALOG, tier_models={AgentTier.MID: "other-model"})
        assert AgentRunRequestBuilder().turn_limit(adapter, AgentTier.MID) is None

    def test_a_tier_without_a_model_has_no_turn_limit(self) -> None:
        adapter = StandInCatalogToolAdapter(CATALOG, tier_models={AgentTier.MID: "mid-model"})
        assert AgentRunRequestBuilder().turn_limit(adapter, AgentTier.STRONG) is None
