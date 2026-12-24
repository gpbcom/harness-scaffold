from __future__ import annotations

# First-party imports
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from tests.contract.ai.skill.fake.bare_tool import BareAiToolAdapter
from tests.contract.ai.skill.fake.command_tool import CommandAiToolAdapter


class TestLack:
    def test_a_tool_with_commands_and_no_skills_takes_the_command_form(self) -> None:
        assert CommandAiToolAdapter().command_form() is FileKind.COMMAND

    def test_the_command_files_of_a_tool_with_no_skills_are_of_the_command_kind(
        self, harness_config: HarnessConfig
    ) -> None:
        adapter = CommandAiToolAdapter()
        names = [command.name for command in adapter.commands().person_commands()]

        found = adapter.command_files(AiToolScope.PROJECT)

        assert names
        assert [spec.path for spec in found] == [f".command-fake/command/{name}.md" for name in names]
        assert {spec.kind for spec in found} == {FileKind.COMMAND}
        assert adapter.files(harness_config, AiToolScope.PROJECT) == found
        assert [template.id for template in adapter.command_templates()] == [spec.template for spec in found]

    def test_a_tool_with_commands_reports_no_lack_of_skills(self) -> None:
        adapter = CommandAiToolAdapter()

        assert adapter.command_form() is FileKind.COMMAND
        assert AdapterCapability.SKILLS not in [lack.capability for lack in adapter.lacks()]

    def test_a_tool_with_neither_has_no_command_form(self) -> None:
        assert BareAiToolAdapter().command_form() is None

    def test_a_tool_with_neither_renders_no_command(self, harness_config: HarnessConfig) -> None:
        adapter = BareAiToolAdapter()
        command = adapter.commands().person_commands()[0]

        assert adapter.command_files(AiToolScope.PROJECT) == []
        assert adapter.command_templates() == []
        assert adapter.command_paths(command, AiToolScope.PROJECT) == []
        assert adapter.files(harness_config, AiToolScope.PROJECT) == []

    def test_a_tool_with_neither_reports_the_gap_once_with_its_name(self) -> None:
        adapter = BareAiToolAdapter()

        found = [lack for lack in adapter.lacks() if lack.capability is AdapterCapability.SKILLS]

        assert len(found) == 1
        assert "Bare Fake" in found[0].message
        assert found[0].replacement == adapter.COMMAND_LACK[0]
        assert found[0].message == adapter.COMMAND_LACK[1].format(name="Bare Fake")
