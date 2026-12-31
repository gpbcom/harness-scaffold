from __future__ import annotations

import asyncio
from pathlib import Path
from typing import ClassVar, Dict, List

import pytest
import typer
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.command.lifecycle.own import OwnCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.own.exception import SEOwnPathNotOwned
from hscaffold.module.lifecycle.own.own import OwnFlow
from tests.module.lifecycle.tty import TtyProbe
from tests.module.lifecycle.uninstall.helpers import install, snapshot


class TestOwnCommand:
    SKILL: ClassVar[str] = ".claude/skills/deploy/SKILL.md"
    ENVIRONMENT: ClassVar[Dict[str, str]] = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}
    HARNESS_YAML: ClassVar[str] = """\
project:
  name: demo
languages: [python]
git:
  host: github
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
        OwnCommand().register(app)
        return CliRunner().invoke(app, arguments, env=self.ENVIRONMENT, input="")

    def _project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        install(tmp_path, AiToolScope.PROJECT)
        (tmp_path / "harness.yaml").write_text(self.HARNESS_YAML, encoding="utf-8")
        skill = tmp_path / self.SKILL
        skill.parent.mkdir(parents=True)
        skill.write_bytes(b"# Deploy\n")
        monkeypatch.chdir(tmp_path)
        return tmp_path

    def _own(self, project: Path) -> None:
        roots = ScopeRoots(project=project, home=project / "home")
        console = TerminalConsole(probe=TtyProbe(answers="y\n"))
        assert asyncio.run(OwnFlow(roots, console=console).add(self.SKILL)) == ExitCode.SUCCESS

    def test_the_own_command_is_a_lifecycle_command(self) -> None:
        assert isinstance(OwnCommand(), LifecycleCommand)
        assert OwnCommand.NAME == "own"

    def test_the_callback_is_the_bound_add(self) -> None:
        command = OwnCommand()
        assert command.callback() == command.add

    def test_own_alone_prints_its_help(self) -> None:
        output = self._invoke(["own"]).output
        assert "add" in output
        assert "remove" in output
        assert OwnCommand.HELP.split(",")[0] in " ".join(output.split())

    def test_the_engine_s_command_line_has_the_own_group(self) -> None:
        application = HscaffoldCommand().application()
        result = CliRunner().invoke(application, ["own", "--help"], prog_name="hscaffold", env=self.ENVIRONMENT)
        assert result.exit_code == 0
        assert "remove" in result.output

    def test_own_add_without_a_terminal_leaves_with_failure_and_writes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        before = snapshot(project)
        result = self._invoke(["own", "add", self.SKILL])
        assert result.exit_code == ExitCode.FAILURE
        assert f"+ team-owned  {self.SKILL}" in result.output
        assert snapshot(project) == before

    def test_own_add_of_a_team_owned_file_leaves_with_success(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self._own(self._project(tmp_path, monkeypatch))
        result = self._invoke(["own", "add", self.SKILL])
        assert result.exit_code == ExitCode.SUCCESS
        assert "already team-owned" in result.output

    def test_own_remove_runs_the_flow_and_leaves_with_its_exit_code(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = self._project(tmp_path, monkeypatch)
        self._own(project)
        before = snapshot(project)
        result = self._invoke(["own", "remove", self.SKILL])
        assert result.exit_code == ExitCode.FAILURE
        assert f"- team-owned  {self.SKILL}" in result.output
        assert snapshot(project) == before

    def test_own_remove_of_an_unlisted_file_is_refused(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self._project(tmp_path, monkeypatch)
        result = self._invoke(["own", "remove", self.SKILL])
        assert isinstance(result.exception, SEOwnPathNotOwned)
