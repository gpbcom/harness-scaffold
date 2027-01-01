from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.orchestrator.run.agent.exception import SEAgentKindCatalogUnreadable
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.model.engine.orchestrator.run.agent.kind.catalog.catalog import AgentKindCatalog
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.model.extension.adapter.ai.run.request.exception import (
    SEAgentRequestInvalidPrompt,
    SEAgentRequestInvalidTaskId,
    SEAgentRequestInvalidTimeout,
)
from hscaffold.model.extension.adapter.ai.run.request.request import AgentRequest
from hscaffold.model.extension.catalog.entry.entry import ModelEntry
from hscaffold.model.extension.catalog.provider.provider import ProviderCatalog
from hscaffold.model.extension.catalog.provider.tier.tier import ProviderTiers
from tests.engine.orchestrator.run.agent.stand_in_catalog_tool import StandInCatalogToolAdapter

READ_ONLY = [AgentTool.READ, AgentTool.SEARCH]
EDITING = [AgentTool.READ, AgentTool.SEARCH, AgentTool.EDIT, AgentTool.WRITE, AgentTool.SHELL]
KINDS = [
    ("planner", AgentTier.STRONG, "read-only", 1800),
    ("reviewer", AgentTier.STRONG, "read-only", 1800),
    ("efficiency-analyst", AgentTier.STRONG, "read-only", 3600),
    ("implementer", AgentTier.MID, "editing", 3600),
    ("test-writer", AgentTier.MID, "editing", 3600),
    ("frontend-implementer", AgentTier.MID, "editing", 3600),
    ("integrator", AgentTier.MID, "editing", 3600),
    ("ticket-writer", AgentTier.MID, "read-only", 1800),
    ("explainer", AgentTier.MID, "editing", 3600),
    ("doc-writer", AgentTier.LIGHT, "editing", 3600),
    ("scribe", AgentTier.LIGHT, "editing", 3600),
    ("verifier", AgentTier.LIGHT, "editing", 3600),
    ("runner", AgentTier.LIGHT, "editing", 3600),
    ("screen-drawer", AgentTier.MID, "read-only", 1800),
    ("mockup-drawer", AgentTier.MID, "read-only", 1800),
    ("spec-writer", AgentTier.LIGHT, "editing", 1800),
    ("spec-reviewer", AgentTier.STRONG, "read-only", 1800),
    ("spec-judge", AgentTier.LIGHT, "none", 300),
    ("data-modeller", AgentTier.MID, "none", 600),
    ("interviewer", AgentTier.MID, "none", 600),
    ("persona-writer", AgentTier.MID, "read-only", 1800),
    ("scenario-writer", AgentTier.MID, "none", 1800),
    ("qa-triager", AgentTier.MID, "read-only", 1800),
    ("convention-analyst", AgentTier.MID, "read-only", 1800),
]
TOOL_SETS = {"none": [], "read-only": READ_ONLY, "editing": EDITING}
READ_ONLY_KINDS = [
    "planner",
    "reviewer",
    "efficiency-analyst",
    "ticket-writer",
    "screen-drawer",
    "mockup-drawer",
    "spec-reviewer",
    "persona-writer",
    "qa-triager",
    "convention-analyst",
]


def shipped_entries() -> Dict[str, Dict[str, JsonValue]]:
    return {kind: {"tier": tier.value, "tools": tools, "timeout-s": time} for kind, tier, tools, time in KINDS}


TIER_MODELS = {AgentTier.STRONG: "big-model", AgentTier.MID: "mid-model", AgentTier.LIGHT: "small-model"}
TURN_LIMITS = {AgentTier.STRONG: 40, AgentTier.MID: 25, AgentTier.LIGHT: 10}
CATALOG = ProviderCatalog(
    provider="stand-in",
    version="1",
    tiers=ProviderTiers.model_validate({tier.value: model for tier, model in TIER_MODELS.items()}),
    models=[ModelEntry(name=TIER_MODELS[tier], turn_limit=TURN_LIMITS[tier]) for tier in AgentTier],
)


class TestAgentRunRequestBuilder:
    @pytest.mark.parametrize(("kind", "tier", "tool_set", "timeout_s"), KINDS)
    def test_each_agent_kind_has_the_tier_tools_and_timeout_of_its_entry(
        self, kind: str, tier: AgentTier, tool_set: str, timeout_s: int
    ) -> None:
        builder = AgentRunRequestBuilder()
        assert builder.tier_for(AgentKind(kind)) == tier
        assert builder.tools_for(AgentKind(kind)) == TOOL_SETS[tool_set]
        assert builder.timeout_for(AgentKind(kind)) == timeout_s

    def test_the_table_covers_every_agent_kind(self) -> None:
        assert [kind for kind, _, _, _ in KINDS] == [kind.value for kind in AgentKind]

    @pytest.mark.parametrize("kind", [AgentKind.TICKET_WRITER, AgentKind.EFFICIENCY_ANALYST])
    def test_the_ticket_writer_and_the_efficiency_analyst_are_now_read_only(self, kind: AgentKind) -> None:
        assert AgentRunRequestBuilder().tools_for(kind) == READ_ONLY

    def test_the_tool_sets_are_those_of_the_builder(self) -> None:
        assert list(AgentRunRequestBuilder.READ_ONLY_TOOLS) == READ_ONLY
        assert list(AgentRunRequestBuilder.EDITING_TOOLS) == EDITING

    def test_the_read_only_kinds_are_listed_in_the_order_of_the_agent_kinds(self) -> None:
        assert AgentRunRequestBuilder().read_only_kinds() == [AgentKind(kind) for kind in READ_ONLY_KINDS]

    def test_the_shipped_catalogue_has_an_entry_for_every_agent_kind(self) -> None:
        catalog = AgentRunRequestBuilder().kind_catalog()
        assert isinstance(catalog, AgentKindCatalog)
        assert set(catalog.kinds.listed()) == set(AgentKind)

    def test_a_custom_section_changes_the_tier_and_the_tools(self, tmp_path: Path) -> None:
        kinds = shipped_entries()
        kinds["planner"] = {"tier": "light", "tools": "editing", "timeout-s": 7}
        path = tmp_path / "app.yaml"
        path.write_text(yaml.safe_dump({"agent-kinds": {"kinds": kinds}}), encoding="utf-8")
        builder = AgentRunRequestBuilder(config=AppConfigFile(path=path))
        assert builder.tier_for(AgentKind.PLANNER) == AgentTier.LIGHT
        assert builder.tools_for(AgentKind.PLANNER) == EDITING
        assert builder.timeout_for(AgentKind.PLANNER) == 7

    def test_the_section_is_read_once_per_instance(self, tmp_path: Path) -> None:
        kinds = shipped_entries()
        path = tmp_path / "app.yaml"
        path.write_text(yaml.safe_dump({"agent-kinds": {"kinds": kinds}}), encoding="utf-8")
        config = AppConfigFile(path=path)
        builder = AgentRunRequestBuilder(config=config)
        catalog = builder.kind_catalog()
        path.unlink()
        config.cache.clear()
        assert builder.kind_catalog() is catalog
        assert builder.tier_for(AgentKind.PLANNER) == AgentTier.STRONG

    @pytest.mark.parametrize(
        "change",
        ["no-section", "missing-kind", "unknown-kind", "unknown-tier", "no-file"],
    )
    def test_a_catalogue_that_cannot_be_read_is_refused(self, tmp_path: Path, change: str) -> None:
        kinds: Dict[str, Dict[str, JsonValue]] = shipped_entries()
        document = {"agent-kinds": {"kinds": kinds}}
        match change:
            case "no-section":
                document = {"other": {}}
            case "missing-kind":
                del kinds["runner"]
            case "unknown-kind":
                kinds["astronaut"] = dict(kinds["runner"])
            case "unknown-tier":
                kinds["runner"]["tier"] = "huge"
        path = tmp_path / "app.yaml"
        if change != "no-file":
            path.write_text(yaml.safe_dump(document), encoding="utf-8")
        builder = AgentRunRequestBuilder(config=AppConfigFile(path=path))
        with pytest.raises(SEAgentKindCatalogUnreadable):
            builder.tier_for(AgentKind.PLANNER)
        with pytest.raises(SEAgentKindCatalogUnreadable):
            builder.tools_for(AgentKind.PLANNER)
        with pytest.raises(SEAgentKindCatalogUnreadable):
            builder.timeout_for(AgentKind.PLANNER)
        with pytest.raises(SEAgentKindCatalogUnreadable):
            builder.read_only_kinds()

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
        assert request.prompt == "Do it.\n\n" + AgentRunRequestBuilder.TIME_LIMIT_LINE.format(timeout_s=600)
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
        assert builder.TURN_LIMIT_LINE.format(max_turns=request.max_turns) in request.prompt
        assert request.prompt.endswith(builder.TIME_LIMIT_LINE.format(timeout_s=request.timeout_s))

    def test_build_without_a_turn_limit_adds_only_the_time_limit_to_the_prompt(self) -> None:
        builder = AgentRunRequestBuilder()
        request = builder.build("K01", AgentKind.IMPLEMENTER, "Do it.", "/work/tree", 600)
        assert request.prompt == "Do it.\n\n" + builder.TIME_LIMIT_LINE.format(timeout_s=600)
        assert request.max_turns is None

    @pytest.mark.parametrize("max_turns", [None, 17], ids=["no-turn-limit", "turn-limit"])
    def test_a_built_prompt_ends_with_the_time_limit_of_the_request(self, max_turns: Optional[int]) -> None:
        builder = AgentRunRequestBuilder()
        request = builder.build("K01", AgentKind.PLANNER, "Plan it.", "/work/tree", 90, max_turns=max_turns)
        assert request.prompt.endswith(builder.TIME_LIMIT_LINE.format(timeout_s=request.timeout_s))
        if request.max_turns is not None:
            assert builder.TURN_LIMIT_LINE.format(max_turns=request.max_turns) in request.prompt

    @pytest.mark.parametrize(
        ("kind", "timeout_s", "max_turns"),
        [
            (AgentKind.IMPLEMENTER, 3600, 25),
            (AgentKind.PLANNER, 1800, 40),
            (AgentKind.SPEC_JUDGE, 300, None),
            (AgentKind.DOC_WRITER, 1, 1),
        ],
    )
    def test_the_limits_read_back_from_the_prompt_are_those_of_the_request(
        self, kind: AgentKind, timeout_s: int, max_turns: Optional[int]
    ) -> None:
        request = AgentRunRequestBuilder().build("K01", kind, "Do it.", "/work/tree", timeout_s, max_turns=max_turns)
        times = [int(value) for value in re.findall(r"Time limit: (\d+) seconds\.", request.prompt)]
        turns = [int(value) for value in re.findall(r"Turn limit: (\d+) turns\.", request.prompt)]
        assert times == [request.timeout_s]
        assert turns == ([] if request.max_turns is None else [request.max_turns])

    def test_an_instruction_without_a_turn_limit_is_the_prompt(self) -> None:
        assert AgentRunRequestBuilder().instruction("Do it.\n", None) == "Do it.\n"

    def test_an_instruction_with_a_turn_limit_ends_with_the_line_naming_it(self) -> None:
        builder = AgentRunRequestBuilder()
        instruction = builder.instruction("Do it.\n", 12)
        assert instruction == "Do it.\n\n" + builder.TURN_LIMIT_LINE.format(max_turns=12)
        assert instruction.endswith("Turn limit: 12 turns. Give your answer before you reach it.")

    def test_an_instruction_with_both_limits_ends_with_the_turn_line_then_the_time_line(self) -> None:
        builder = AgentRunRequestBuilder()
        instruction = builder.instruction("Do it.\n", 12, 600)
        turn_line = builder.TURN_LIMIT_LINE.format(max_turns=12)
        time_line = builder.TIME_LIMIT_LINE.format(timeout_s=600)
        assert instruction == "Do it.\n\n" + turn_line + "\n" + time_line
        assert instruction.endswith("Time limit: 600 seconds. Give your answer before you reach it.")

    def test_an_instruction_with_only_a_timeout_ends_with_the_time_line(self) -> None:
        builder = AgentRunRequestBuilder()
        instruction = builder.instruction("Do it.\n", None, 600)
        assert instruction == "Do it.\n\n" + builder.TIME_LIMIT_LINE.format(timeout_s=600)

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
