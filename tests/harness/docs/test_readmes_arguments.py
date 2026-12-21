"""readmes.py answers ``--help`` and refuses an argument it does not know before it draws anything (TKT-33)."""

from __future__ import annotations

from pathlib import Path
from typing import ClassVar, List

import pytest

from bootstrap_harness.docs.commands.readmes_command import ReadmesCommand
from bootstrap_harness.docs.readme_sources import ReadmeSources
from tests.harness.docs.helpers import GOOD_README, repository


class TestReadmesArguments:
    IMAGE: ClassVar[str] = "![graphify graph of backend/shared/outbox](.graphify/graph.svg)\n"
    REASON: ClassVar[str] = "> No code graph: this folder holds no code yet.\n"

    def _command(self, root: Path) -> ReadmesCommand:
        """Return the command on a tree whose one README folder, ``plugins``, holds no code: nothing runs graphify."""
        repository(root, {"plugins/README.md": GOOD_README.replace(self.IMAGE, self.REASON)})
        return ReadmesCommand(ReadmeSources(root))

    @pytest.mark.parametrize(
        "argv",
        [
            ["graph", "--help"],
            ["graph", "-h"],
            ["graph", "--folder", "plugins", "--help"],
            ["graph", "--all", "--help"],
            ["check", "-h"],
            ["folders", "--help"],
            ["--help"],
        ],
    )
    def test_help_prints_the_usage_and_does_no_work(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str], argv: List[str]
    ) -> None:
        readmes = self._command(tmp_path)
        assert readmes.handle(argv) == 0
        captured = capsys.readouterr()
        assert captured.out == f"{ReadmesCommand.USAGE}\n"
        assert "plugins" not in captured.out
        assert not (tmp_path / "plugins" / ".graphify").exists()

    @pytest.mark.parametrize(
        ("argv", "named"),
        [
            (["graph", "--folders", "plugins"], "'--folders'"),
            (["graph", "--dry-run"], "'--dry-run'"),
            (["graph", "plugins"], "'plugins'"),
            (["graph", "--changed"], "'--changed'"),
            (["check", "--folder"], "--folder needs one"),
            (["check", "--folder", "--changed"], "--folder needs one"),
            (["graph", "--all", "--changed"], "'--changed'"),
            (["verify", "--changed"], "'verify'"),
            (["folders", "--all"], "'--all'"),
            (["draw"], "'draw'"),
        ],
    )
    def test_an_argument_the_action_does_not_accept_is_refused_before_any_work(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str], argv: List[str], named: str
    ) -> None:
        readmes = self._command(tmp_path)
        assert readmes.handle(argv) == 2
        captured = capsys.readouterr()
        assert captured.out == ""
        usage, problem = captured.err.splitlines()
        assert usage == ReadmesCommand.USAGE
        assert named in problem
        assert not (tmp_path / "plugins" / ".graphify").exists()

    def test_no_argument_is_refused(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        assert self._command(tmp_path).handle([]) == 2
        assert capsys.readouterr().err == f"{ReadmesCommand.USAGE}\n"

    @pytest.mark.parametrize("argv", [["graph"], ["graph", "--all", "--folder", "plugins"]])
    def test_graph_draws_nothing_unless_told_every_graph_or_the_folders(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str], argv: List[str]
    ) -> None:
        assert self._command(tmp_path).handle(argv) == 2
        captured = capsys.readouterr()
        assert captured.out == ""
        assert captured.err == f"{ReadmesCommand.USAGE}\n"
        assert not (tmp_path / "plugins" / ".graphify").exists()

    @pytest.mark.parametrize(
        ("argv", "out"),
        [
            (["folders"], "plugins\n"),
            (["folders", "--folder", "plugins/"], "plugins\n"),
            (["graph", "--folder", "plugins"], "plugins: no code, no graph\n"),
            (["graph", "--folder", "plugins", "--folder", "plugins"], "plugins: no code, no graph\n" * 2),
            (["check"], ""),
            (["check", "--folder", "plugins"], ""),
        ],
    )
    def test_the_accepted_forms_still_work(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str], argv: List[str], out: str
    ) -> None:
        assert self._command(tmp_path).handle(argv) == 0
        assert capsys.readouterr().out == out
