from __future__ import annotations

import importlib.metadata
from typing import List, Optional

import typer
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.core.terminal.version.version import PackageVersion


class TestHscaffoldCommand:
    ENV = {"NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb"}

    def _invoke(self, runner: CliRunner, args: List[str], command: Optional[HscaffoldCommand] = None) -> Result:
        application = (command or HscaffoldCommand()).application()
        return runner.invoke(application, args, prog_name="hscaffold", env=self.ENV)

    def test_the_application_is_a_typer_application(self) -> None:
        assert isinstance(HscaffoldCommand().application(), typer.Typer)

    def test_version_prints_the_installed_version_and_exits_zero(self) -> None:
        result = self._invoke(CliRunner(), ["--version"])
        assert result.exit_code == 0
        assert result.stdout == f"hscaffold {importlib.metadata.version('harness-scaffold')}\n"

    def test_version_uses_the_injected_package_version(self) -> None:
        version = PackageVersion()
        result = self._invoke(CliRunner(), ["--version"], HscaffoldCommand(version=version))
        assert result.exit_code == 0
        assert result.stdout == f"hscaffold {version.read()}\n"

    def test_help_lists_usage_the_description_and_the_two_options(self) -> None:
        result = self._invoke(CliRunner(), ["--help"])
        assert result.exit_code == 0
        for expected in ("Usage:", HscaffoldCommand.HELP, "--version", "--help"):
            assert expected in result.stdout

    def test_help_lists_every_command_with_one_line_of_help(self) -> None:
        application = HscaffoldCommand().application()
        result = CliRunner().invoke(application, ["--help"], prog_name="hscaffold", env=self.ENV)
        assert result.exit_code == 0
        for info in application.registered_commands:
            name = info.name or (info.callback.__name__ if info.callback else "")
            assert name in result.stdout
            assert info.help

    def test_the_interview_command_is_registered_with_its_help(self) -> None:
        application = HscaffoldCommand().application()
        names = {info.name: info.help for info in application.registered_commands}
        assert names.get("interview")

    def test_the_init_command_is_registered_with_its_help(self) -> None:
        application = HscaffoldCommand().application()
        names = {info.name: info.help for info in application.registered_commands}
        assert names.get("init")

    def test_the_adopt_command_is_registered_with_its_help(self) -> None:
        application = HscaffoldCommand().application()
        names = {info.name: info.help for info in application.registered_commands}
        assert names.get("adopt")

    def test_the_rule_group_is_registered_with_its_help_and_listed(self) -> None:
        application = HscaffoldCommand().application()
        groups = {group.name: group.help for group in application.registered_groups}
        assert groups.get("rule")
        result = CliRunner().invoke(application, ["--help"], prog_name="hscaffold", env=self.ENV)
        assert "rule" in result.stdout

    def test_the_ticket_group_is_registered_with_its_help_and_listed(self) -> None:
        application = HscaffoldCommand().application()
        groups = {group.name: group.help for group in application.registered_groups}
        assert groups.get("ticket")
        result = CliRunner().invoke(application, ["--help"], prog_name="hscaffold", env=self.ENV)
        assert "ticket" in result.stdout

    def test_the_board_group_is_registered_with_its_help_and_listed(self) -> None:
        application = HscaffoldCommand().application()
        groups = {group.name: group.help for group in application.registered_groups}
        assert groups.get("board")
        result = CliRunner().invoke(application, ["--help"], prog_name="hscaffold", env=self.ENV)
        assert "board" in result.stdout

    def test_the_company_group_is_registered_with_its_help_and_listed(self) -> None:
        application = HscaffoldCommand().application()
        groups = {group.name: group.help for group in application.registered_groups}
        assert groups.get("company")
        result = self._invoke(CliRunner(), ["--help"])
        assert "company" in result.stdout

    def test_company_help_of_the_real_application_lists_update(self) -> None:
        result = self._invoke(CliRunner(), ["company", "--help"])
        assert result.exit_code == 0
        assert "update" in result.stdout

    def test_company_update_help_of_the_real_application_offers_rollback(self) -> None:
        result = self._invoke(CliRunner(), ["company", "update", "--help"])
        assert result.exit_code == 0
        assert "--rollback" in result.stdout

    def test_the_hook_command_is_registered_with_its_help(self) -> None:
        application = HscaffoldCommand().application()
        names = {info.name: info.help for info in application.registered_commands}
        assert names.get("hook")

    def test_version_twice_on_one_runner_gives_the_same_result(self) -> None:
        runner = CliRunner()
        first = self._invoke(runner, ["--version"])
        second = self._invoke(runner, ["--version"])
        assert (first.stdout, first.exit_code) == (second.stdout, second.exit_code)
