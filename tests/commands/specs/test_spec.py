from __future__ import annotations

import typer
from typer.testing import CliRunner

from hscaffold.commands.hscaffold import HscaffoldCommand
from hscaffold.commands.specs.spec import SpecCommand
from hscaffold.commands.specs.spec_init import SpecInitCommand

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
        assert SpecInitCommand.NAME in commands
        assert commands[SpecInitCommand.NAME].help == SpecInitCommand.HELP

    def test_spec_help_lists_init(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["spec", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        assert SpecInitCommand.NAME in result.output
        assert SpecInitCommand.HELP.split(".")[0] in " ".join(result.output.split())

    def test_the_names_and_helps_are_the_pinned_ones(self) -> None:
        assert SpecCommand.NAME == "spec"
        assert SpecInitCommand.NAME == "init"
