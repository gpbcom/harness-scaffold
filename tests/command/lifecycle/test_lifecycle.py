from __future__ import annotations

from pathlib import Path

import pytest
import typer
from typer.testing import CliRunner

from hscaffold.command.lifecycle.doctor import DoctorCommand
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.command.lifecycle.uninstall import UninstallCommand
from hscaffold.command.lifecycle.upgrade import UpgradeCommand

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}


class TestLifecycleCommand:
    def nothing(self) -> None:
        return None

    @pytest.mark.parametrize("command", [DoctorCommand(), UpgradeCommand(), UninstallCommand()], ids=lambda c: c.NAME)
    def test_every_lifecycle_command_shares_the_base(self, command: LifecycleCommand) -> None:
        assert isinstance(command, LifecycleCommand)

    @pytest.mark.parametrize(
        ("command", "method"),
        [(DoctorCommand(), "doctor"), (UpgradeCommand(), "upgrade"), (UninstallCommand(), "uninstall")],
        ids=["doctor", "upgrade", "uninstall"],
    )
    def test_the_callback_is_the_bound_method_named_after_the_command(
        self, command: LifecycleCommand, method: str
    ) -> None:
        assert command.callback() == getattr(command, method)
        assert method == command.NAME

    def test_register_adds_the_command_under_its_name_and_help(self) -> None:
        app = typer.Typer(add_completion=False)
        app.callback()(self.nothing)
        UninstallCommand().register(app)
        result = CliRunner().invoke(app, ["--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        assert UninstallCommand.NAME in result.output
        assert UninstallCommand.HELP.split(",")[0] in " ".join(result.output.split())

    def test_the_roots_are_the_current_folder_and_the_home_folder(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(tmp_path)
        roots = DoctorCommand()._roots()
        assert roots.project == tmp_path
        assert roots.home == Path.home()
