from __future__ import annotations

import re
from pathlib import Path
from typing import List

import pytest
import typer
import yaml
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.workflow import WorkflowCommand
from hscaffold.module.lifecycle.workflow.exception import SEWorkflowNotPinned
from tests.module.lifecycle.command.helpers import snapshot

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb"}


class TestWorkflowCommand:
    @pytest.fixture
    def project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        project = tmp_path / "project"
        home = tmp_path / "home"
        project.mkdir()
        home.mkdir()
        (project / "README.md").write_text("# A project\n", encoding="utf-8")
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        return project

    def nothing(self) -> None:
        return None

    def run(self, arguments: List[str]) -> Result:
        app = typer.Typer(add_completion=False)
        app.callback()(self.nothing)
        WorkflowCommand().register(app)
        return CliRunner().invoke(app, ["workflow", *arguments], env=ENVIRONMENT)

    @pytest.mark.parametrize("name", ["update", "new", "check", "explain"])
    def test_the_workflow_help_lists_each_of_its_commands(self, name: str) -> None:
        result = self.run(["--help"])
        assert result.exit_code == 0
        assert re.search(rf"\b{name}\b", result.output)

    def test_the_help_of_the_application_lists_workflow(self) -> None:
        result = CliRunner().invoke(HscaffoldCommand().application(), ["--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        assert re.search(r"\bworkflow\b", result.output)

    def test_check_accepts_the_shipped_default_and_changes_no_file(self, project: Path) -> None:
        before = snapshot(project)
        result = self.run(["check"])
        assert result.exit_code == 0, result.output
        assert snapshot(project) == before

    def test_explain_prints_a_flowchart_and_changes_no_file(self, project: Path) -> None:
        before = snapshot(project)
        result = self.run(["explain"])
        assert result.exit_code == 0, result.output
        assert "flowchart TD" in result.output
        assert snapshot(project) == before

    def test_update_without_a_lock_says_it_is_already_up_to_date(self, project: Path) -> None:
        result = self.run(["update"])
        assert result.exit_code == 0, result.output
        assert "Already up to date." in result.output

    def test_a_dry_run_of_update_writes_nothing(self, project: Path) -> None:
        before = snapshot(project)
        result = self.run(["update", "--dry-run"])
        assert result.exit_code == 0, result.output
        assert snapshot(project) == before

    def test_a_rollback_of_a_pack_without_a_lock_raises_that_it_is_not_pinned(self, project: Path) -> None:
        result = self.run(["update", "--rollback", "default"])
        assert isinstance(result.exception, SEWorkflowNotPinned), result.output

    def test_new_with_yes_writes_the_team_pack_and_exits_0(self, project: Path) -> None:
        result = self.run(["new", "--from", "default", "--yes"])
        assert result.exit_code == 0, result.output
        assert (project / ".hscaffold" / "workflows" / "default.yaml").is_file()

    def test_new_writes_an_extension_of_the_shipped_pack_that_holds_no_change(self, project: Path) -> None:
        result = self.run(["new", "--from", "default", "--yes"])
        assert result.exit_code == 0, result.output
        written = (project / ".hscaffold" / "workflows" / "default.yaml").read_text(encoding="utf-8")
        data = yaml.safe_load(written)
        assert data.get("extends", "").startswith("default@")
        assert not data.get("changes")
        assert "steps" not in data

    def test_new_with_copy_writes_the_whole_pack_and_exits_0(self, project: Path) -> None:
        result = self.run(["new", "--from", "default", "--copy", "--yes"])
        assert result.exit_code == 0, result.output
        written = (project / ".hscaffold" / "workflows" / "default.yaml").read_text(encoding="utf-8")
        data = yaml.safe_load(written)
        assert data["steps"]
        assert "extends" not in data

    def test_the_help_of_new_lists_copy(self) -> None:
        result = self.run(["new", "--help"])
        assert result.exit_code == 0, result.output
        assert "--copy" in result.output

    def test_new_without_yes_and_without_a_terminal_writes_nothing_and_exits_1(self, project: Path) -> None:
        before = snapshot(project)
        result = self.run(["new", "--from", "default"])
        assert result.exit_code == 1, result.output
        assert snapshot(project) == before
