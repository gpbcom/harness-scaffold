"""The pre-commit hook formats the staged Python files, after GitFlow, never stages work the person left unstaged, and
draws no README graph: the graphs are drawn when the phase ends (TKT-13, TKT-15, TKT-29)."""

from __future__ import annotations

from pathlib import Path

from tests.harness.gitflow.helpers import git
from tests.harness.tidy_staged.helpers import (
    CODE,
    GRAPH,
    OTHER_GRAPH,
    README,
    UVX_LOG,
    tidy_repo,
    uvx_runs,
    with_fake_uvx,
    write,
)


class TestTidyStagedHook:
    def test_a_fully_staged_python_file_is_formatted_and_staged_again(self, tmp_path: Path) -> None:
        main = tidy_repo(tmp_path)
        write(main, {"a.py": "x=1\n"})
        git(main, "add", "a.py")
        result = git(main, "commit", "-m", "an unformatted file")
        assert result.returncode == 0, result.stderr
        assert git(main, "show", "HEAD:a.py").stdout == "x = 1\n"
        assert (main / "a.py").read_text(encoding="utf-8") == "x = 1\n"
        assert git(main, "status", "--porcelain").stdout == ""
        assert "formatted and staged a.py" in result.stderr

    def test_a_partially_staged_unformatted_file_is_refused_and_left_as_it_is(self, tmp_path: Path) -> None:
        main = tidy_repo(tmp_path)
        write(main, {"a.py": "x = 1\n"})
        git(main, "add", "a.py")
        assert git(main, "commit", "-m", "formatted").returncode == 0
        write(main, {"a.py": "x=2\n"})
        git(main, "add", "a.py")
        write(main, {"a.py": "x=2\ny=3\n"})
        result = git(main, "commit", "-m", "half staged")
        assert result.returncode == 1
        assert "a.py is not formatted as staged and has unstaged changes" in result.stderr
        assert "uv run ruff format a.py" in result.stderr
        assert git(main, "show", ":a.py").stdout == "x=2\n"
        assert (main / "a.py").read_text(encoding="utf-8") == "x=2\ny=3\n"
        assert git(main, "log", "-1", "--format=%s").stdout.strip() == "formatted"

    def test_a_partially_staged_formatted_file_goes_through_untouched(self, tmp_path: Path) -> None:
        main = tidy_repo(tmp_path)
        write(main, {"a.py": "x = 2\n"})
        git(main, "add", "a.py")
        write(main, {"a.py": "x = 2\ny=3\n"})
        result = git(main, "commit", "-m", "half staged")
        assert result.returncode == 0, result.stderr
        assert git(main, "show", "HEAD:a.py").stdout == "x = 2\n"
        assert (main / "a.py").read_text(encoding="utf-8") == "x = 2\ny=3\n"

    def test_a_commit_that_makes_a_graph_stale_draws_none(self, tmp_path: Path) -> None:
        main = tidy_repo(tmp_path)
        write(main, {README: "# Package\n", CODE: "export const a = 1;\n", OTHER_GRAPH: "<svg/>\n"})
        git(main, "add", "-A")
        log = tmp_path / "uvx.log"
        result = git(main, "commit", "-m", "a package", PATH=with_fake_uvx(tmp_path), **{UVX_LOG: str(log)})
        assert result.returncode == 0, result.stderr
        assert uvx_runs(log) == []
        assert "graph" not in result.stderr
        assert not (main / GRAPH).exists()
        assert git(main, "status", "--porcelain").stdout == ""

    def test_gitflow_still_refuses_first_and_nothing_is_tidied(self, tmp_path: Path) -> None:
        main = tidy_repo(tmp_path)
        git(main, "checkout", "-q", "develop")
        write(main, {"a.py": "x=1\n"})
        git(main, "add", "a.py")
        result = git(main, "commit", "-m", "on develop")
        assert result.returncode == 1
        assert "GitFlow" in result.stderr
        assert "formatted and staged" not in result.stderr
        assert git(main, "show", ":a.py").stdout == "x=1\n"
