from __future__ import annotations

import re
from pathlib import Path
from typing import List, Tuple

import pytest
import typer
from typer.testing import CliRunner

from hscaffold.commands.hscaffold_command import HscaffoldCommand
from hscaffold.commands.upgrade_command import UpgradeCommand
from hscaffold.models.ai_adapters.file_specs.file_spec import FileSpec
from tests.lifecycle.commands.helpers import MANAGED_PATHS, snapshot
from tests.lifecycle.echo_adapter import EchoAdapter
from tests.lifecycle.fixed_toolset import FixedToolset

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "120", "TERM": "dumb"}


class TestUpgradeCommand:
    def application(self, specs: List[FileSpec], templates: Path) -> typer.Typer:
        toolset = FixedToolset({"claude-code": EchoAdapter(specs)}, templates)
        app = typer.Typer(add_completion=False)
        app.callback()(self.nothing)
        app.command(name=UpgradeCommand.NAME, help=UpgradeCommand.HELP)(UpgradeCommand(toolset=toolset).upgrade)
        return app

    def nothing(self) -> None:
        return None

    def run(
        self,
        arguments: List[str],
        specs: List[FileSpec],
        templates: Path,
        project: Path,
        home: Path,
        monkeypatch: pytest.MonkeyPatch,
    ) -> Tuple[int, str]:
        monkeypatch.chdir(project)
        monkeypatch.setenv("HOME", str(home))
        result = CliRunner().invoke(self.application(specs, templates), ["upgrade", *arguments], env=ENVIRONMENT)
        return result.exit_code, result.output

    def test_the_help_of_the_application_lists_upgrade_uninstall_and_doctor(self) -> None:
        result = CliRunner().invoke(HscaffoldCommand().application(), ["--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        flat = " ".join(result.output.split())
        for name, help_text in (
            ("upgrade", "Preview every change to the managed files"),
            ("uninstall", "Remove the managed files of one scope"),
            ("doctor", "Report what is installed in each scope"),
        ):
            assert re.search(rf"\b{name}\b", result.output)
            assert help_text in flat

    def test_the_upgrade_help_lists_its_three_options(self) -> None:
        result = CliRunner().invoke(HscaffoldCommand().application(), ["upgrade", "--help"], env=ENVIRONMENT)
        assert result.exit_code == 0
        for option in ("--scope", "--dry-run", "--yes"):
            assert option in result.output

    def test_without_yes_and_without_a_terminal_it_names_yes_writes_nothing_and_exits_1(
        self, specs: List[FileSpec], templates: Path, project: Path, home: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        before = snapshot(project)
        code, output = self.run([], specs, templates, project, home, monkeypatch)
        assert code == 1
        assert "--yes" in output
        assert snapshot(project) == before

    def test_a_dry_run_changes_no_byte(
        self, specs: List[FileSpec], templates: Path, project: Path, home: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        before = snapshot(project)
        code, _ = self.run(["--dry-run"], specs, templates, project, home, monkeypatch)
        assert code == 0
        assert snapshot(project) == before

    def test_yes_writes_the_managed_files_and_exits_0(
        self, specs: List[FileSpec], templates: Path, project: Path, home: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        code, _ = self.run(["--yes"], specs, templates, project, home, monkeypatch)
        assert code == 0
        for path in MANAGED_PATHS:
            assert (project / path).is_file()
        assert (project / ".hscaffold" / "manifest.json").is_file()

    def test_a_second_run_with_yes_says_it_is_up_to_date_and_changes_nothing(
        self, specs: List[FileSpec], templates: Path, project: Path, home: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        self.run(["--yes"], specs, templates, project, home, monkeypatch)
        before = snapshot(project)
        code, output = self.run(["--yes"], specs, templates, project, home, monkeypatch)
        assert code == 0
        assert "Already up to date." in output
        assert snapshot(project) == before

    def test_an_override_file_is_unchanged_by_an_upgrade(
        self, specs: List[FileSpec], templates: Path, project: Path, home: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        override = project / ".hscaffold" / "overrides" / MANAGED_PATHS[0]
        override.parent.mkdir(parents=True)
        override.write_bytes(b"Team rule one.\n")
        before = (override.read_bytes(), override.stat().st_mtime_ns)
        code, _ = self.run(["--yes"], specs, templates, project, home, monkeypatch)
        assert code == 0
        assert (override.read_bytes(), override.stat().st_mtime_ns) == before
        assert (project / MANAGED_PATHS[0]).read_bytes() == b"Team rule one.\n"
