from __future__ import annotations

# Standard library imports
from logging import INFO, WARNING
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.skill.check import CommandSkillCheck
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.skill.catalog.catalog import HarnessCommandCatalog
from hscaffold.model.core.skill.command.command import HarnessCommand
from hscaffold.model.core.skill.command.enums import CommandKind


class TestCommandSkillCheck:
    def _adapters(self, config: HarnessConfig, scope: AiToolScope) -> List[AiToolAdapter]:
        return AdapterLookup().ai_tools(config, scope, None)

    def _claude_path(self, config: HarnessConfig, command: HarnessCommand) -> str:
        adapter = self._adapters(config, AiToolScope.PROJECT)[0]
        return adapter.command_paths(command, AiToolScope.PROJECT)[0]

    def test_a_clean_folder_has_no_problem(
        self,
        skill_check: CommandSkillCheck,
        harness_config: HarnessConfig,
        project_folder: Path,
        home_folder: Path,
    ) -> None:
        assert skill_check.problems(harness_config, project_folder, home_folder) == []

    def test_a_command_added_without_its_skill_is_named_for_each_chosen_tool(
        self,
        harness_config: HarnessConfig,
        catalog: HarnessCommandCatalog,
        project_folder: Path,
        home_folder: Path,
    ) -> None:
        added = HarnessCommand(
            name="claim-take",
            words=["claim", "take"],
            kind=CommandKind.PERSON,
            summary="Claim a ticket.",
        )
        larger = HarnessCommandCatalog(commands=[*catalog.commands, added])

        problems = CommandSkillCheck(catalog=larger).problems(harness_config, project_folder, home_folder)

        adapters = self._adapters(harness_config, AiToolScope.PROJECT)
        expected = sum(len(adapter.command_paths(added, AiToolScope.PROJECT)) for adapter in adapters)
        assert len(problems) == expected
        for adapter in adapters:
            prefix = f"{adapter.DISPLAY_NAME}: command {added.line()} has no skill {added.name} at "
            assert any(problem.startswith(prefix) for problem in problems)

    def test_a_skill_file_removed_by_hand_is_one_problem(
        self,
        skill_check: CommandSkillCheck,
        harness_config: HarnessConfig,
        person_commands: List[HarnessCommand],
        project_folder: Path,
        home_folder: Path,
    ) -> None:
        path = self._claude_path(harness_config, person_commands[0])
        (project_folder / path).unlink()

        problems = skill_check.problems(harness_config, project_folder, home_folder)

        prefix = "Claude Code: command hscaffold ticket approve has no skill tickets-approve at "
        assert len(problems) == 1
        assert problems[0].startswith(prefix)
        assert problems[0].replace("\\", "/").endswith(f"{path}.")

    def test_a_skill_file_that_does_not_run_its_command_is_named(
        self,
        skill_check: CommandSkillCheck,
        harness_config: HarnessConfig,
        person_commands: List[HarnessCommand],
        project_folder: Path,
        home_folder: Path,
    ) -> None:
        path = self._claude_path(harness_config, person_commands[0])
        (project_folder / path).write_text("Show the board.\n", encoding="utf-8")

        problems = skill_check.problems(harness_config, project_folder, home_folder)

        assert len(problems) == 1
        assert problems[0].startswith("Claude Code: skill tickets-approve at ")
        assert problems[0].replace("\\", "/").endswith(f"{path} does not run hscaffold ticket approve.")

    def test_the_problems_come_sorted(
        self,
        skill_check: CommandSkillCheck,
        harness_config: HarnessConfig,
        home_folder: Path,
        tmp_path: Path,
    ) -> None:
        problems = skill_check.problems(harness_config, tmp_path / "empty", home_folder)

        assert len(problems) == 4
        assert problems == sorted(problems)

    def test_a_tool_at_the_global_scope_is_checked_under_the_home_folder(
        self,
        skill_check: CommandSkillCheck,
        harness_config: HarnessConfig,
        person_commands: List[HarnessCommand],
        home_folder: Path,
        tmp_path: Path,
    ) -> None:
        data = harness_config.model_dump(mode="json", by_alias=True, exclude_none=True)
        data["ai-tools"] = [{"id": "claude-code", "scope": "global"}]
        config = HarnessConfig.model_validate(data)
        adapter = self._adapters(config, AiToolScope.GLOBAL)[0]
        for command in person_commands:
            for path in adapter.command_paths(command, AiToolScope.GLOBAL):
                target = home_folder / str(adapter.GLOBAL_ROOT).removeprefix("~/") / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(f"Run `{command.line()}`.\n", encoding="utf-8")

        assert skill_check.problems(config, tmp_path / "empty", home_folder) == []

    def test_each_problem_is_logged_as_a_warning_and_their_count_as_information(
        self,
        skill_check: CommandSkillCheck,
        harness_config: HarnessConfig,
        home_folder: Path,
        tmp_path: Path,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        with caplog.at_level(INFO, logger="hscaffold.engine.skill.check"):
            problems = skill_check.problems(harness_config, tmp_path / "empty", home_folder)

        records = [record for record in caplog.records if record.name == "hscaffold.engine.skill.check"]
        warnings = [record.getMessage() for record in records if record.levelno == WARNING]
        assert len(warnings) == len(problems)
        assert all(any(problem in message for message in warnings) for problem in problems)
        assert any(record.levelno == INFO for record in records)
