from __future__ import annotations

import re
from pathlib import Path
from typing import List

import pytest
import typer
from typer.testing import CliRunner, Result

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.command.mcp.mcp import McpCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.mcp.exception import SEMcpLibraryMissing
from hscaffold.module.mcp.library.library import McpLibrary

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb"}


class TestMcpCommand:
    @pytest.fixture(autouse=True)
    def project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        project = tmp_path / "project"
        home = tmp_path / "home"
        project.mkdir()
        home.mkdir()
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        return project

    def _nothing(self) -> None:
        return None

    def _run(self, arguments: List[str]) -> Result:
        app = typer.Typer(add_completion=False)
        app.callback()(self._nothing)
        McpCommand(library=McpLibrary(module="hscaffold_absent_library")).register(app)
        return CliRunner().invoke(app, ["mcp", *arguments], env=ENVIRONMENT)

    def test_the_command_is_a_lifecycle_command_named_mcp(self) -> None:
        assert isinstance(McpCommand(), LifecycleCommand)
        assert McpCommand.NAME == "mcp"

    def test_the_callback_is_the_bound_serve_method(self) -> None:
        command = McpCommand()
        assert command.callback() == command.serve

    def test_the_mcp_help_lists_serve(self) -> None:
        result = self._run(["--help"])
        assert result.exit_code == 0, result.output
        assert re.search(r"\bserve\b", result.output)

    def test_serving_without_the_library_names_the_extra_and_prints_nothing_on_standard_output(
        self, project: Path
    ) -> None:
        result = self._run(["serve"])
        error = result.exception
        assert isinstance(error, SEMcpLibraryMissing), result.output
        assert "harness-scaffold[mcp]" in error.message
        assert error.exit_code == ExitCode.FAILURE
        assert result.stdout == ""
        assert list(project.iterdir()) == []

    def test_the_application_registers_the_mcp_group_and_lists_it(self) -> None:
        application = HscaffoldCommand().application()
        groups = {group.name: group.help for group in application.registered_groups}
        assert groups.get("mcp") == McpCommand.HELP
        result = CliRunner().invoke(application, ["--help"], prog_name="hscaffold", env=ENVIRONMENT)
        assert result.exit_code == 0
        assert re.search(r"\bmcp\b", result.output)
