from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict, List

import pytest
from typer.testing import CliRunner, Result

from hscaffold.command.adoption.adopt import AdoptCommand
from hscaffold.command.hscaffold import HscaffoldCommand

ENVIRONMENT = {"NO_COLOR": "1", "COLUMNS": "200", "TERM": "dumb"}


class TestAdoptCommandOptions:
    @pytest.fixture
    def project(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
        """Move into a managed project, with a home and a state folder outside it."""
        folder = tmp_path / "project"
        home = tmp_path / "home"
        folder.mkdir()
        home.mkdir()
        (folder / "harness.yaml").write_text("{}\n", encoding="utf-8")
        monkeypatch.chdir(folder)
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))
        monkeypatch.setenv("XDG_STATE_HOME", str(home / "state"))
        return folder

    def _run(self, *arguments: str) -> Result:
        return CliRunner().invoke(
            HscaffoldCommand().application(), ["adopt", *arguments], prog_name="hscaffold", env=ENVIRONMENT
        )

    def _hashes(self, root: Path) -> Dict[str, str]:
        return {
            path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else ""
            for path in sorted(root.rglob("*"))
        }

    @pytest.mark.parametrize(
        ("option", "name"),
        [("--yes", "YES_HELP"), ("--dry-run", "DRY_RUN_HELP")],
    )
    def test_the_help_lists_the_option_with_its_help(self, option: str, name: str) -> None:
        result = self._run("--help")
        assert result.exit_code == 0
        assert option in result.output
        assert getattr(AdoptCommand, name) in " ".join(result.output.split())

    @pytest.mark.parametrize("options", [["--dry-run"], ["--yes"], ["--yes", "--dry-run"]])
    def test_an_already_managed_project_is_left_unchanged(self, project: Path, options: List[str]) -> None:
        before = self._hashes(project)
        result = self._run(*options)
        assert result.exit_code == 0
        assert self._hashes(project) == before
