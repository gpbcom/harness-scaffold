from __future__ import annotations

import typer
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.spec.impact import SpecImpactCommand
from hscaffold.command.spec.spec import SpecCommand

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}


class TestSpecCommand:
    def _group(self) -> typer.models.TyperInfo:
        app = HscaffoldCommand().application()
        groups = [group for group in app.registered_groups if group.name == SpecCommand.NAME]
        assert len(groups) == 1
        return groups[0]

    def test_the_application_has_a_spec_group_with_its_help(self) -> None:
        group = self._group()
        assert group.typer_instance is not None
        assert group.help == SpecCommand.HELP
        assert group.typer_instance.info.help == SpecCommand.HELP

    def test_the_spec_group_holds_the_init_command_with_its_help(self) -> None:
        group = self._group()
        assert group.typer_instance is not None
        commands = {command.name: command for command in group.typer_instance.registered_commands}
        assert "init" in commands
        assert commands["init"].help == SpecCommand.INIT_HELP

    def test_the_spec_group_holds_the_new_command_with_its_help(self) -> None:
        group = self._group()
        assert group.typer_instance is not None
        commands = {command.name: command for command in group.typer_instance.registered_commands}
        assert "new" in commands
        assert commands["new"].help == SpecCommand.NEW_HELP

    def test_the_spec_group_holds_the_check_command_with_its_help(self) -> None:
        group = self._group()
        assert group.typer_instance is not None
        commands = {command.name: command for command in group.typer_instance.registered_commands}
        assert "check" in commands
        assert commands["check"].help == SpecCommand.CHECK_HELP

    def test_the_spec_group_holds_the_impact_command_with_its_help(self) -> None:
        group = self._group()
        assert group.typer_instance is not None
        commands = {command.name: command for command in group.typer_instance.registered_commands}
        assert "impact" in commands
        assert commands["impact"].help == SpecImpactCommand.HELP

    def test_spec_help_lists_impact(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        assert "impact" in result.output
        assert SpecImpactCommand.HELP.split(",")[0] in " ".join(result.output.split())

    def test_spec_help_lists_check(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        assert "check" in result.output
        assert SpecCommand.CHECK_HELP.split(":")[0] in " ".join(result.output.split())

    def test_spec_help_lists_new(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        assert "new" in result.output
        assert SpecCommand.NEW_HELP.split(".")[0] in " ".join(result.output.split())

    def test_spec_help_lists_init(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        assert "init" in result.output
        assert SpecCommand.INIT_HELP.split(".")[0] in " ".join(result.output.split())

    def test_the_spec_group_holds_the_retro_gui_and_change_sub_groups(self) -> None:
        group = self._group()
        assert group.typer_instance is not None
        subgroups = group.typer_instance.registered_groups
        assert [subgroup.name for subgroup in subgroups] == ["retro", "gui", "change"]
        change = subgroups[2].typer_instance
        assert change is not None
        assert [command.name for command in change.registered_commands] == ["new", "check", "merge", "archive"]

    def test_the_spec_retro_group_holds_its_six_commands_in_order(self) -> None:
        group = self._group()
        assert group.typer_instance is not None
        subgroups = group.typer_instance.registered_groups
        assert subgroups[0].name == "retro"
        retro = subgroups[0].typer_instance
        assert retro is not None
        assert [command.name for command in retro.registered_commands] == [
            "inventory",
            "skeleton",
            "new",
            "check",
            "gate",
            "findings",
        ]

    def test_the_names_are_the_pinned_ones(self) -> None:
        group = self._group()
        assert group.typer_instance is not None
        assert SpecCommand.NAME == "spec"
        assert [command.name for command in group.typer_instance.registered_commands] == [
            "init",
            "new",
            "check",
            "impact",
            "generate",
        ]
