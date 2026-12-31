from __future__ import annotations

# Standard library imports
from typing import ClassVar, Tuple, Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.skill.command.command import HarnessCommand
from hscaffold.model.extension.adapter.ai.enums import AdapterCapability, FileKind
from hscaffold.model.extension.adapter.ai.file.spec.spec import FileSpec


class TestSchedulerCommands:
    SKILLS: ClassVar[Tuple[str, ...]] = ("board-watch", "board-babysit", "board-schedule")
    WITH_SCHEDULER: ClassVar[Tuple[Tuple[Type[AiToolAdapter], str], ...]] = (
        (ClaudeCodeAdapter, ".claude/skills"),
        (CodexAdapter, ".agents/skills"),
    )

    def _command(self, adapter: AiToolAdapter, name: str) -> HarnessCommand:
        found = [command for command in adapter.commands().person_commands() if command.name == name]

        assert found, f"{name} is not a person command of the catalogue"
        return found[0]

    def _spec(self, adapter: AiToolAdapter, name: str) -> FileSpec:
        template = f"{adapter.ID}-command-{name}"
        found = [spec for spec in adapter.command_files(AiToolScope.PROJECT) if spec.template == template]

        assert len(found) == 1, f"{adapter.ID} lists no single file for {name}"
        return found[0]

    @pytest.mark.parametrize(("adapter_class", "folder"), WITH_SCHEDULER)
    def test_a_tool_with_a_scheduler_renders_the_three_skills_in_catalogue_order(
        self, adapter_class: Type[AiToolAdapter], folder: str
    ) -> None:
        adapter = adapter_class()

        rendered = adapter.rendered_commands()

        assert rendered == adapter.commands().person_commands()
        assert [command.name for command in rendered if command.name in self.SKILLS] == list(self.SKILLS)

    @pytest.mark.parametrize(("adapter_class", "folder"), WITH_SCHEDULER)
    @pytest.mark.parametrize("name", SKILLS)
    def test_a_tool_with_a_scheduler_holds_the_skill_file_in_its_skills_folder(
        self, adapter_class: Type[AiToolAdapter], folder: str, name: str
    ) -> None:
        adapter = adapter_class()
        path = f"{folder}/{name}/SKILL.md"

        spec = self._spec(adapter, name)

        assert (spec.kind, spec.path) == (FileKind.SKILL, path)
        assert adapter.command_paths(self._command(adapter, name), AiToolScope.PROJECT) == [path]
        assert f"{adapter.ID}-command-{name}" in [template.id for template in adapter.command_templates()]

    @pytest.mark.parametrize(("adapter_class", "folder"), WITH_SCHEDULER)
    @pytest.mark.parametrize(("name", "expected"), [(SKILLS[0], False), (SKILLS[1], True), (SKILLS[2], True)])
    def test_the_side_effects_of_a_skill_file_are_those_of_its_command(
        self, adapter_class: Type[AiToolAdapter], folder: str, name: str, expected: bool
    ) -> None:
        adapter = adapter_class()

        assert adapter.side_effects(self._spec(adapter, name)) is expected

    def test_a_tool_without_a_scheduler_leaves_out_only_the_commands_that_need_one(self) -> None:
        adapter = GeminiAdapter()
        person = adapter.commands().person_commands()

        names = [command.name for command in adapter.rendered_commands()]

        assert adapter.desktop_profile().scheduler is None
        assert names == [command.name for command in person if command.name != "board-schedule"]
        assert [name for name in names if name in self.SKILLS] == ["board-watch", "board-babysit"]

    def test_a_tool_without_a_scheduler_has_no_file_template_or_path_for_board_schedule(self) -> None:
        adapter = GeminiAdapter()
        schedule = self._command(adapter, "board-schedule")

        paths = [spec.path for spec in adapter.command_files(AiToolScope.PROJECT)]

        assert ".gemini/skills/board-watch/SKILL.md" in paths
        assert ".gemini/skills/board-babysit/SKILL.md" in paths
        assert ".gemini/skills/board-schedule/SKILL.md" not in paths
        assert "gemini-command-board-schedule" not in [template.id for template in adapter.command_templates()]
        assert adapter.command_paths(schedule, AiToolScope.PROJECT) == []

    def test_a_tool_without_a_scheduler_lacks_the_scheduled_run_and_says_what_replaces_it(self) -> None:
        profile = GeminiAdapter().desktop_profile()

        replacements = [
            lack.replacement for lack in profile.lacks if lack.capability is AdapterCapability.SCHEDULED_RUN
        ]

        assert AdapterCapability.SCHEDULED_RUN in profile.lacking()
        assert len(replacements) == 1
        assert replacements[0].strip()
