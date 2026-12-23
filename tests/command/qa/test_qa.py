from __future__ import annotations

import typer
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.qa.doctor import QaDoctorCommand
from hscaffold.command.qa.personas import QaPersonasCommand
from hscaffold.command.qa.qa import QaCommand

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}


class TestQaCommand:
    def test_the_application_has_a_qa_group_with_its_help(self) -> None:
        app = HscaffoldCommand().application()
        groups = [group for group in app.registered_groups if group.name == QaCommand.NAME]
        assert len(groups) == 1
        assert groups[0].typer_instance is not None
        assert groups[0].help == QaCommand.HELP
        assert groups[0].typer_instance.info.help == QaCommand.HELP

    def test_the_qa_group_holds_the_personas_command_with_its_help(self) -> None:
        app = HscaffoldCommand().application()
        group = next(group for group in app.registered_groups if group.name == QaCommand.NAME)
        assert group.typer_instance is not None
        commands = {command.name: command for command in group.typer_instance.registered_commands}
        assert QaPersonasCommand.NAME in commands
        assert commands[QaPersonasCommand.NAME].help == QaPersonasCommand.HELP

    def test_qa_help_lists_personas(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["qa", "--help"], prog_name="hscaffold", env=ENVIRONMENT)
        assert result.exit_code == 0
        assert "personas" in result.output
        assert QaPersonasCommand.HELP.split(".")[0] in " ".join(result.output.split())

    def test_qa_help_lists_doctor(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["qa", "--help"], prog_name="hscaffold", env=ENVIRONMENT)
        assert result.exit_code == 0
        assert QaDoctorCommand.NAME in result.output

    def test_qa_help_lists_replay(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["qa", "--help"], prog_name="hscaffold", env=ENVIRONMENT)
        assert result.exit_code == 0
        assert "replay" in result.output

    def test_the_root_help_lists_qa(self) -> None:
        app = HscaffoldCommand().application()
        result = CliRunner().invoke(app, ["--help"], prog_name="hscaffold", env=ENVIRONMENT)
        assert result.exit_code == 0
        assert QaCommand.NAME in result.output

    def test_register_adds_the_qa_group_to_a_fresh_application(self) -> None:
        app = typer.Typer()
        QaCommand().register(app)
        names = [group.name for group in app.registered_groups]
        assert names == [QaCommand.NAME]
