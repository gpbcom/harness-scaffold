"""A missing tool never blocks a commit: the pre-commit step notes it and lets the commit through, since CI checks the
format and the graphs anyway (TKT-13, TKT-24, TKT-29)."""

from __future__ import annotations

from pathlib import Path

import pytest

from bootstrap_harness.github.staged.commands.tidy_staged_command import TidyStagedCommand
from bootstrap_harness.github.staged.staged_tidier import StagedTidier
from bootstrap_harness.layout.derived_files import DerivedFiles
from bootstrap_harness.layout.python_formatter import PythonFormatter
from tests.harness.gitflow.helpers import git
from tests.harness.tidy_staged.helpers import CODE, FOLDER, OTHER_GRAPH, README, only_git, write


def a_staged_repo(base: Path) -> Path:
    main = base / "main"
    main.mkdir()
    git(main, "init", "-q", "-b", "feature/tidy")
    write(main, {"a.py": "x=1\n", README: "# Package\n", CODE: "export const a = 1;\n", OTHER_GRAPH: "<svg/>\n"})
    git(main, "add", "-A")
    return main


def a_tidier_without_ruff(base: Path) -> StagedTidier:
    return StagedTidier(DerivedFiles(formatter=PythonFormatter(repository=base / "no-ruff")))


class TestStagedTidier:
    def test_missing_ruff_and_uvx_are_notes_and_the_commit_goes_through(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_staged_repo(tmp_path)
        monkeypatch.setenv("PATH", only_git(tmp_path))
        outcome = a_tidier_without_ruff(tmp_path).tidy(main)
        assert outcome.refusals == []
        assert outcome.formatted == []
        assert outcome.redrawn == []
        assert outcome.notes == [
            "the staged Python files are not formatted: ruff is not installed.",
            f"the graph of {FOLDER} is not redrawn: uvx is not installed.",
        ]
        assert (main / "a.py").read_text(encoding="utf-8") == "x=1\n"

    def test_the_command_prints_the_notes_and_exits_0(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
    ) -> None:
        main = a_staged_repo(tmp_path)
        monkeypatch.setenv("PATH", only_git(tmp_path))
        monkeypatch.chdir(main / FOLDER)
        assert TidyStagedCommand(a_tidier_without_ruff(tmp_path)).handle([]) == 0
        captured = capsys.readouterr()
        assert captured.out == ""
        assert "note: the staged Python files are not formatted: ruff is not installed." in captured.err

    def test_nothing_staged_is_nothing_to_do(self, tmp_path: Path) -> None:
        main = tmp_path / "main"
        main.mkdir()
        git(main, "init", "-q", "-b", "feature/tidy")
        write(main, {"a.py": "x=1\n"})
        outcome = StagedTidier().tidy(main)
        assert outcome == ([], [], [], [])
        assert (main / "a.py").read_text(encoding="utf-8") == "x=1\n"

    def test_the_command_takes_no_argument(self) -> None:
        assert TidyStagedCommand().handle(["--all"]) == 2

    def test_a_repository_without_any_graph_draws_none_and_notes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_staged_repo(tmp_path)
        git(main, "rm", "-q", "--cached", OTHER_GRAPH)
        monkeypatch.setenv("PATH", only_git(tmp_path))
        outcome = a_tidier_without_ruff(tmp_path).tidy(main)
        assert outcome.redrawn == []
        assert outcome.notes == ["the staged Python files are not formatted: ruff is not installed."]
