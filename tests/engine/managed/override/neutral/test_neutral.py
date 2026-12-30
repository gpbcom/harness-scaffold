from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.managed.override.exception import SEOverrideInvalid
from hscaffold.engine.managed.override.neutral.neutral import NeutralOverride
from hscaffold.engine.managed.override.override import OverrideFolder
from hscaffold.model.core.agent.definition.definition import AgentDefinition
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from tests.engine.managed.override.override.helpers import write_override

PLANNER_PATH = "agent/planner.md"
SKILL_PATH = "skill/release/SKILL.md"
SKILL_TEXT = "---\nname: release\n---\nRelease the project.\n"


class TestNeutralOverride:
    def definition(self) -> AgentDefinition:
        return AgentDefinition(
            kind=AgentKind.PLANNER,
            description="Plans the work. Use when a ticket needs a plan.",
            tier=AgentTier.STRONG,
            tools=[AgentTool.READ, AgentTool.SEARCH],
            handoff="The plan.",
            instructions="Plan the ticket.",
        )

    def extension(self, root: Path, target: str, text: str) -> bytes:
        return f"{OverrideFolder(root).header(target)}\n{text}\n".encode()

    def test_the_neutral_folders_and_the_skill_file_are_named(self) -> None:
        assert NeutralOverride.AGENT_FOLDER == "agent"
        assert NeutralOverride.SKILL_FOLDER == "skill"
        assert NeutralOverride.SKILL_FILE == "SKILL.md"

    def test_the_path_of_an_agent_override_is_named_after_its_kind(self, tmp_path: Path) -> None:
        assert NeutralOverride(tmp_path).agent_path(AgentKind.TEST_WRITER) == "agent/test-writer.md"

    def test_the_path_of_a_skill_override_is_named_after_the_skill(self, tmp_path: Path) -> None:
        assert NeutralOverride(tmp_path).skill_path("release") == SKILL_PATH

    def test_an_agent_without_an_override_is_the_same_definition(self, tmp_path: Path) -> None:
        definition = self.definition()
        neutral = NeutralOverride(tmp_path)
        assert neutral.agent(definition) is definition
        assert neutral.applied() == []

    def test_a_replace_override_replaces_the_instructions_of_an_agent(self, tmp_path: Path) -> None:
        write_override(tmp_path, PLANNER_PATH, b"Plan it our way.\n")
        definition = self.definition()
        changed = NeutralOverride(tmp_path).agent(definition)
        assert changed.instructions.strip() == "Plan it our way."
        assert changed.model_copy(update={"instructions": definition.instructions}) == definition
        assert definition.instructions == "Plan the ticket."

    def test_an_extend_override_appends_to_the_instructions_of_an_agent(self, tmp_path: Path) -> None:
        write_override(tmp_path, PLANNER_PATH, self.extension(tmp_path, PLANNER_PATH, "Ask before you split."))
        changed = NeutralOverride(tmp_path).agent(self.definition())
        assert changed.instructions.startswith("Plan the ticket.\n")
        assert "Ask before you split." in changed.instructions
        assert OverrideFolder.HEADER_TEXT not in changed.instructions

    def test_the_override_of_another_kind_leaves_an_agent_unchanged(self, tmp_path: Path) -> None:
        write_override(tmp_path, "agent/reviewer.md", b"Review it our way.\n")
        definition = self.definition()
        assert NeutralOverride(tmp_path).agent(definition) is definition

    def test_the_override_of_a_tool_file_does_not_change_the_neutral_agent(self, tmp_path: Path) -> None:
        write_override(tmp_path, ".claude/agents/planner.md", b"Only for one tool.\n")
        definition = self.definition()
        assert NeutralOverride(tmp_path).agent(definition) is definition

    def test_a_skill_without_an_override_keeps_its_text(self, tmp_path: Path) -> None:
        neutral = NeutralOverride(tmp_path)
        assert neutral.skill("release", SKILL_TEXT) == SKILL_TEXT
        assert neutral.applied() == []

    def test_a_replace_override_replaces_the_text_of_a_skill(self, tmp_path: Path) -> None:
        write_override(tmp_path, SKILL_PATH, b"Release it our way.\n")
        assert NeutralOverride(tmp_path).skill("release", SKILL_TEXT) == "Release it our way.\n"

    def test_an_extend_override_appends_to_the_text_of_a_skill(self, tmp_path: Path) -> None:
        write_override(tmp_path, SKILL_PATH, self.extension(tmp_path, SKILL_PATH, "Tell the team."))
        assert NeutralOverride(tmp_path).skill("release", SKILL_TEXT) == f"{SKILL_TEXT}Tell the team.\n"

    def test_the_applied_overrides_are_listed_sorted(self, tmp_path: Path) -> None:
        write_override(tmp_path, SKILL_PATH, b"Release it our way.\n")
        write_override(tmp_path, PLANNER_PATH, b"Plan it our way.\n")
        neutral = NeutralOverride(tmp_path)
        neutral.skill("release", SKILL_TEXT)
        neutral.skill("board", SKILL_TEXT)
        neutral.agent(self.definition())
        assert neutral.applied() == [PLANNER_PATH, SKILL_PATH]

    def test_the_given_overrides_folder_is_the_one_read(self, tmp_path: Path) -> None:
        write_override(tmp_path, SKILL_PATH, b"From the other folder.\n", folder="other")
        neutral = NeutralOverride(tmp_path, overrides=OverrideFolder(tmp_path, folder="other"))
        assert neutral.skill("release", SKILL_TEXT) == "From the other folder.\n"

    def test_an_agent_override_that_is_not_utf_8_is_refused(self, tmp_path: Path) -> None:
        write_override(tmp_path, PLANNER_PATH, b"\xff\xfe bad")
        neutral = NeutralOverride(tmp_path)
        definition = self.definition()
        with pytest.raises(SEOverrideInvalid):
            neutral.agent(definition)

    def test_a_skill_override_that_is_not_utf_8_is_refused(self, tmp_path: Path) -> None:
        write_override(tmp_path, SKILL_PATH, b"\xff\xfe bad")
        neutral = NeutralOverride(tmp_path)
        with pytest.raises(SEOverrideInvalid):
            neutral.skill("release", SKILL_TEXT)
