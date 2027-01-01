from __future__ import annotations

import subprocess
from pathlib import Path
from typing import ClassVar, Dict, List

import pytest
import typer
from typer.testing import CliRunner, Result

from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.command.lifecycle.override.override import OverrideCommand
from hscaffold.core.config.people.settings.settings import PersonalSettingsFile
from hscaffold.core.exception.enums import ExitCode
from tests.module.lifecycle.uninstall.helpers import snapshot


class TestOverrideCommand:
    ENVIRONMENT: ClassVar[Dict[str, str]] = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
    USAGE_ERROR: ClassVar[int] = 2
    OVERRIDE: ClassVar[str] = ".hscaffold/overrides/rules/style.md"
    HARNESS_YAML: ClassVar[str] = """\
project:
  name: demo
languages: [python]
git:
  host: github
  development-branch: develop
project-management:
  tool: none
ai-tools:
  - {id: claude-code, scope: project}
"""

    def _nothing(self) -> None:
        return None

    def _invoke(self, arguments: List[str]) -> Result:
        app = typer.Typer(add_completion=False)
        app.callback()(self._nothing)
        OverrideCommand().register(app)
        return CliRunner().invoke(app, arguments, env=self.ENVIRONMENT, input="")

    def _write(self, path: Path, text: str) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _git(self, folder: Path, *arguments: str) -> str:
        done = subprocess.run(["git", *arguments], cwd=folder, check=True, capture_output=True, encoding="utf-8")
        return done.stdout

    def _home(self, folder: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        """A home folder of its own, so that the settings of whoever runs the tests are never read."""
        folder.mkdir(parents=True, exist_ok=True)
        monkeypatch.setenv("HOME", str(folder))
        monkeypatch.setenv("USERPROFILE", str(folder))
        monkeypatch.setenv("APPDATA", str(folder / "AppData" / "Roaming"))
        return folder

    def _project(self, folder: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        self._write(folder / "harness.yaml", self.HARNESS_YAML)
        monkeypatch.chdir(folder)
        return folder

    def _publishable_project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        """A project whose ``develop`` branch is pushed to a bare repository, its ``origin``."""
        project = self._project(tmp_path / "project", monkeypatch)
        self._git(tmp_path, "init", "-q", "--bare", "origin.git")
        self._git(project, "init", "-q", "--initial-branch=develop")
        self._git(project, "config", "user.name", "Sample Author")
        self._git(project, "config", "user.email", "sample@example.com")
        self._git(project, "add", "-A")
        self._git(project, "commit", "-q", "-m", "Initial commit")
        self._git(project, "remote", "add", "origin", str(tmp_path / "origin.git"))
        self._git(project, "push", "-q", "-u", "origin", "develop")
        return project

    def _refs(self, repository: Path) -> str:
        return self._git(repository, "for-each-ref", "--format=%(refname) %(objectname)")

    def test_the_override_command_is_a_lifecycle_command(self) -> None:
        assert isinstance(OverrideCommand(), LifecycleCommand)
        assert OverrideCommand.NAME == "override"

    def test_the_callback_is_the_bound_propose(self) -> None:
        command = OverrideCommand()
        assert command.callback() == command.propose

    def test_register_adds_the_override_group_whose_help_lists_propose(self) -> None:
        result = self._invoke(["override", "--help"])
        output = " ".join(result.output.split())
        assert result.exit_code == ExitCode.SUCCESS
        assert OverrideCommand.HELP in output
        assert "propose" in output

    @pytest.mark.parametrize("named", ["--to", "project", "company", "engine", "--dry-run", "--yes"])
    def test_the_help_of_propose_names_its_options_and_levels(self, named: str) -> None:
        result = self._invoke(["override", "propose", "--help"])
        assert result.exit_code == ExitCode.SUCCESS
        assert named in result.output

    @pytest.mark.parametrize("options", [[], ["--to", "global"]])
    def test_a_missing_or_unknown_level_is_a_usage_error_that_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, options: List[str]
    ) -> None:
        self._home(tmp_path / "home", monkeypatch)
        project = self._project(tmp_path / "project", monkeypatch)
        self._write(project / self.OVERRIDE, "Use short sentences.\n")
        before = snapshot(project)
        result = self._invoke(["override", "propose", self.OVERRIDE, *options])
        assert result.exit_code == self.USAGE_ERROR
        assert "--to" in result.output
        assert snapshot(project) == before

    def test_proposing_to_the_engine_shows_the_proposal_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = self._home(tmp_path / "home", monkeypatch)
        project = self._project(tmp_path / "project", monkeypatch)
        self._write(project / self.OVERRIDE, "Use short sentences.\n")
        before = (snapshot(project), snapshot(home))
        result = self._invoke(["override", "propose", self.OVERRIDE, "--to", "engine"])
        assert result.exit_code == ExitCode.SUCCESS, result.output
        assert "rules/style.md" in result.output
        assert (snapshot(project), snapshot(home)) == before

    def test_a_dry_run_to_the_project_shows_the_preview_and_pushes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        home = self._home(tmp_path / "home", monkeypatch)
        self._write(PersonalSettingsFile(home=home).path(), "method:\n  overrides-dir: ~/method\n")
        variant = self._write(home / "method" / "agents" / "reviewer.md", "Ask for a test for each finding.\n")
        project = self._publishable_project(tmp_path, monkeypatch)
        remote = tmp_path / "origin.git"
        before = (self._refs(remote), self._refs(project), self._git(project, "status", "--porcelain"))
        result = self._invoke(["override", "propose", str(variant), "--to", "project", "--dry-run"])
        assert result.exit_code == ExitCode.SUCCESS, result.output
        assert "reviewer" in result.output
        assert (self._refs(remote), self._refs(project), self._git(project, "status", "--porcelain")) == before
