from __future__ import annotations

# Standard library imports
from typing import FrozenSet, List, Tuple

# Third-party imports
import pytest
import yaml

# First-party imports
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.exception import SEAdapterTierUnknown
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from tests.extension.adapter.ai.tool.agent.pack_ai_tool import PackAiTool


class TestAgent:
    def _planner(self, description: str = "Plans a ticket. Use when a ticket needs its plan.") -> AgentDefinition:
        return AgentDefinition(
            kind=AgentKind.PLANNER,
            description=description,
            tier=AgentTier.STRONG,
            tools=[AgentTool.READ, AgentTool.SEARCH],
            handoff="The PLAN.md, awaiting approval.",
            instructions="Plan the ticket.",
        )

    def _spec(self, path: str, template: str) -> FileSpec:
        return FileSpec(kind=FileKind.AGENT, path=path, template=template, template_version="1")

    def test_the_body_holds_the_instructions_then_the_hand_off(self) -> None:
        body = PackAiTool().agent_body(self._planner())

        assert body == "Plan the ticket.\n\n## Hand-off\n\nThe PLAN.md, awaiting approval.\n"

    def test_an_agent_file_holds_the_front_matter_then_the_body(self) -> None:
        adapter = PackAiTool()

        text = adapter.render_agent(self._planner())

        assert text == (
            "---\n"
            "name: planner\n"
            "description: Plans a ticket. Use when a ticket needs its plan.\n"
            "model: big-model\n"
            "tools: Read, Grep, Glob\n"
            "---\n\n" + adapter.agent_body(self._planner())
        )

    @pytest.mark.parametrize(
        ("missing", "keys"),
        [
            (frozenset(), ["name", "description", "model", "tools"]),
            (frozenset({AdapterCapability.TIERS}), ["name", "description", "tools"]),
            (frozenset({AdapterCapability.TOOL_LIMITS}), ["name", "description", "model"]),
            (frozenset({AdapterCapability.TIERS, AdapterCapability.TOOL_LIMITS}), ["name", "description"]),
        ],
    )
    def test_the_front_matter_holds_a_key_only_when_the_tool_has_its_capability(
        self, monkeypatch: pytest.MonkeyPatch, missing: FrozenSet[AdapterCapability], keys: List[str]
    ) -> None:
        monkeypatch.setattr(PackAiTool, "CAPABILITIES", frozenset(AdapterCapability) - missing)

        front_matter = PackAiTool().render_agent(self._planner()).split("---\n")[1]

        assert list(yaml.safe_load(front_matter)) == keys

    def test_a_description_that_yaml_would_misread_is_quoted(self) -> None:
        description = "Plans: a ticket #1. Use when a ticket needs its plan."

        front_matter = PackAiTool().render_agent(self._planner(description)).split("---\n")[1]

        assert yaml.safe_load(front_matter)["description"] == description

    def test_an_agent_of_a_tier_without_a_model_is_refused(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(PackAiTool, "TIER_MODELS", {})

        with pytest.raises(SEAdapterTierUnknown):
            PackAiTool().render_agent(self._planner())

    def test_the_tool_names_of_an_agent_are_listed_once_in_order(self) -> None:
        implementer = PackAiTool().agent_pack().agents[1]

        assert PackAiTool().agent_tools(implementer) == ["Edit", "Write", "Bash"]

    def test_one_agent_file_is_listed_per_kind_of_the_pack_in_pack_order(self) -> None:
        assert PackAiTool().agent_files(AiToolScope.PROJECT) == [
            self._spec("agent/planner.md", "agent/planner"),
            self._spec("agent/implementer.md", "agent/implementer"),
        ]

    def test_every_copy_of_a_kind_shares_the_template_of_the_kind(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(PackAiTool, "_agent_copies", lambda adapter, kind: [kind.value, f"{kind.value}-copy"])

        files = PackAiTool().agent_files(AiToolScope.PROJECT)

        assert [(spec.path, spec.template) for spec in files] == [
            ("agent/planner.md", "agent/planner"),
            ("agent/planner-copy.md", "agent/planner"),
            ("agent/implementer.md", "agent/implementer"),
            ("agent/implementer-copy.md", "agent/implementer"),
        ]

    @pytest.mark.parametrize(
        ("capabilities", "kinds"),
        [
            (
                frozenset(AdapterCapability) - {AdapterCapability.AGENTS},
                (FileKind.INSTRUCTIONS, FileKind.AGENT),
            ),
            (frozenset(AdapterCapability), (FileKind.INSTRUCTIONS,)),
        ],
    )
    def test_no_agent_file_is_listed_without_the_capability_or_the_kind(
        self,
        monkeypatch: pytest.MonkeyPatch,
        capabilities: FrozenSet[AdapterCapability],
        kinds: Tuple[FileKind, ...],
    ) -> None:
        monkeypatch.setattr(PackAiTool, "CAPABILITIES", capabilities)
        monkeypatch.setattr(PackAiTool, "PROJECT_KINDS", kinds)

        assert PackAiTool().agent_files(AiToolScope.PROJECT) == []

    def test_the_files_hold_the_own_agent_skill_and_command_files_in_order(self, harness_config: HarnessConfig) -> None:
        own = FileSpec(kind=FileKind.INSTRUCTIONS, path="AGENTS.md", template="own", template_version="1")

        files = PackAiTool([own]).files(harness_config, AiToolScope.PROJECT)

        assert [spec.path for spec in files] == [
            "AGENTS.md",
            "agent/planner.md",
            "agent/implementer.md",
            "skill/interview.md",
            "skill/release.md",
            "skill/tickets-run.md",
            "skill/board-show.md",
        ]

    def test_a_path_two_lists_hold_is_listed_once(self, harness_config: HarnessConfig) -> None:
        own = self._spec("agent/planner.md", "own")

        files = PackAiTool([own]).files(harness_config, AiToolScope.PROJECT)

        assert [spec.path for spec in files].count("agent/planner.md") == 1
