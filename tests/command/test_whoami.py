from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.command.whoami import WhoamiCommand
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from tests.module.lifecycle.whoami.helpers import write_project

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}


class TestWhoamiCommand:
    @pytest.fixture
    def moved(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        """Move the current folder and the home into the test's folder, and give the project its harness.yaml."""
        project = tmp_path / "project"
        home = tmp_path / "home"
        project.mkdir()
        home.mkdir()
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        monkeypatch.setenv("APPDATA", str(home / "AppData" / "Roaming"))
        write_project(project)
        return home

    def _run(self, *arguments: str) -> Result:
        return CliRunner().invoke(
            HscaffoldCommand().application(), ["whoami", *arguments], prog_name="hscaffold", env=ENVIRONMENT
        )

    def test_the_command_is_a_lifecycle_command_named_whoami(self) -> None:
        command = WhoamiCommand()
        assert isinstance(command, LifecycleCommand)
        assert WhoamiCommand.NAME == "whoami"
        assert command.callback() == command.whoami

    def test_the_command_is_registered_in_the_application_with_its_help(self) -> None:
        result = CliRunner().invoke(
            HscaffoldCommand().application(), ["--help"], prog_name="hscaffold", env=ENVIRONMENT
        )
        assert result.exit_code == 0
        assert WhoamiCommand.NAME in result.output
        assert WhoamiCommand.HELP.split(",")[0] in " ".join(result.output.split())

    def test_the_set_option_is_in_the_help_of_the_command(self) -> None:
        result = self._run("--help")
        assert result.exit_code == 0
        assert "--set" in result.output
        assert WhoamiCommand.SET_HELP.split(",")[0] in " ".join(result.output.split())

    def test_set_passes_the_handle_to_the_flow(self, moved: Path) -> None:
        result = self._run("--set", "ana")
        assert result.exit_code == 0
        assert PersonalSettingsFile(home=moved).read().team.me == "ana"
        assert "Ana Martin" in result.output

    def test_set_can_correct_the_handle(self, moved: Path) -> None:
        self._run("--set", "ana")
        assert self._run("--set", "bob").exit_code == 0
        assert PersonalSettingsFile(home=moved).read().team.me == "bob"

    def test_the_exit_code_is_the_one_of_the_flow(self, moved: Path) -> None:
        result = self._run()
        assert result.exit_code == 1
        assert "hscaffold whoami --set" in result.output
        assert PersonalSettingsFile(home=moved).read().team.me is None

    def test_a_person_recorded_gives_success_with_no_handle(self, moved: Path) -> None:
        self._run("--set", "bob")
        result = self._run()
        assert result.exit_code == 0
        assert "Bob Stone" in result.output
