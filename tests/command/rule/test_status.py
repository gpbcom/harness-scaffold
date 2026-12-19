from __future__ import annotations

import os
import shutil
import subprocess
import sysconfig
from pathlib import Path
from typing import Dict

import pytest
import typer
from typer.testing import CliRunner

from hscaffold.command.hscaffold import HscaffoldCommand
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.command.rule.status import StatusLineCommand


class TestStatusLineCommand:
    ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}

    def _isolate(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> Path:
        folder = tmp_path / "outside"
        folder.mkdir()
        monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
        monkeypatch.chdir(folder)
        return folder

    def _environment(self, tmp_path: Path) -> Dict[str, str]:
        environment = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
        return {**environment, **self.ENVIRONMENT, "GIT_CEILING_DIRECTORIES": str(tmp_path)}

    def test_the_status_line_command_is_a_lifecycle_command_named_status_line(self) -> None:
        assert isinstance(StatusLineCommand(), LifecycleCommand)
        assert StatusLineCommand.NAME == "status-line"

    def test_the_callback_is_the_bound_status_line(self) -> None:
        command = StatusLineCommand()
        assert command.callback() == command.status_line

    def test_register_adds_a_command_named_status_line_with_its_help(self) -> None:
        app = typer.Typer(add_completion=False)
        StatusLineCommand().register(app)
        helps = {info.name: info.help for info in app.registered_commands}
        assert helps.get("status-line") == StatusLineCommand.HELP
        assert StatusLineCommand.HELP

    def test_hscaffold_registers_the_status_line_command_with_its_help(self) -> None:
        application = HscaffoldCommand().application()
        helps = {info.name: info.help for info in application.registered_commands}
        assert helps.get("status-line") == StatusLineCommand.HELP

    def test_the_status_line_command_appears_in_the_help_of_hscaffold(self) -> None:
        application = HscaffoldCommand().application()
        result = CliRunner().invoke(application, ["--help"], prog_name="hscaffold", env=self.ENVIRONMENT)
        assert result.exit_code == 0
        assert "status-line" in result.stdout

    def test_it_exits_zero_in_a_folder_outside_git_and_prints_one_line(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        self._isolate(monkeypatch, tmp_path)
        application = HscaffoldCommand().application()
        result = CliRunner().invoke(application, ["status-line"], prog_name="hscaffold", env=self.ENVIRONMENT)
        assert result.exit_code == 0
        assert result.stdout == "branch none  running none  board unknown\n"

    def test_it_reads_nothing_from_the_standard_input(self, tmp_path: Path) -> None:
        script = shutil.which("hscaffold", path=sysconfig.get_path("scripts"))
        assert script is not None
        folder = tmp_path / "outside"
        folder.mkdir()
        process = subprocess.Popen(
            [script, "status-line"],
            cwd=folder,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=self._environment(tmp_path),
        )
        try:
            returncode = process.wait(timeout=60)
            assert process.stdout is not None
            out = process.stdout.read().decode("utf-8")
        finally:
            if process.stdin is not None:
                process.stdin.close()
            if process.stdout is not None:
                process.stdout.close()
            if process.stderr is not None:
                process.stderr.close()
            process.kill()
        assert returncode == 0
        assert out == "branch none  running none  board unknown\n"
