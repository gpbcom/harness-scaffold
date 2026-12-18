from __future__ import annotations

from pathlib import Path
from typing import Dict

from tests.harness.tickets.helpers import SHARED_BRANCH, add_remote, git, make_repo
from tests.harness.tickets.sync.helpers import head_of, snapshot, tickets

ORIGIN_DEVELOP = "origin/develop"
GRAPH = "src/.graphify/graph.svg"


def write(main: Path, name: str, text: str) -> None:
    path = main / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def behind_develop(tmp_path: Path) -> Path:
    """The main checkout on ``feature/tickets``, with no commit of its own, two commits behind ``origin/develop``,
    which changed ``shared.txt`` and the graph and added ``added.txt``."""
    main = make_repo(tmp_path)
    for name in ("shared.txt", "local.txt", GRAPH):
        write(main, name, "base\n")
    git(main, "add", "-A")
    git(main, "commit", "-q", "-m", "base")
    add_remote(main)
    git(main, "branch", SHARED_BRANCH)
    write(main, "shared.txt", "develop's version\n")
    write(main, GRAPH, "develop's graph\n")
    git(main, "commit", "-q", "-am", "merged on GitHub")
    write(main, "added.txt", "added on develop\n")
    git(main, "add", "added.txt")
    git(main, "commit", "-q", "-m", "merged on GitHub again")
    git(main, "push", "-q", "origin", "develop")
    git(main, "checkout", "-q", SHARED_BRANCH)
    return main


def local_work(main: Path) -> Dict[str, str]:
    """Uncommitted and untracked files that ``develop`` did not touch, as a running ticket and the person leave."""
    files = {"local.txt": "changed, not committed\n", "docs/tickets/T9.01/PLAN.md": "# Plan\n", "notes.txt": "mine\n"}
    for name, text in files.items():
        write(main, name, text)
    return files


def contents(main: Path, files: Dict[str, str]) -> Dict[str, str]:
    return {name: (main / name).read_text(encoding="utf-8") for name in files}


class TestMainCheckoutFollows:
    def test_a_main_checkout_behind_develop_is_fast_forwarded_with_its_files_kept(self, tmp_path: Path) -> None:
        main = behind_develop(tmp_path)
        files = local_work(main)
        status = git(main, "status", "--porcelain", "--untracked-files=all")
        result = tickets(main, main, "sync")
        assert result.returncode == 0, result.stderr
        assert f"{SHARED_BRANCH} fast-forwarded to {ORIGIN_DEVELOP} in the main checkout (2 commits)" in result.stdout
        assert head_of(main, SHARED_BRANCH) == head_of(main, ORIGIN_DEVELOP)
        assert git(main, "rev-parse", "--abbrev-ref", "HEAD") == SHARED_BRANCH
        assert contents(main, files) == files
        assert git(main, "status", "--porcelain", "--untracked-files=all") == status
        assert (main / "shared.txt").read_text(encoding="utf-8") == "develop's version\n"
        assert (main / "added.txt").read_text(encoding="utf-8") == "added on develop\n"

    def test_a_second_sync_does_nothing(self, tmp_path: Path) -> None:
        main = behind_develop(tmp_path)
        local_work(main)
        assert tickets(main, main, "sync").returncode == 0
        before = snapshot(main)
        status = git(main, "status", "--porcelain", "--untracked-files=all")
        again = tickets(main, main, "sync")
        assert again.returncode == 0, again.stderr
        assert SHARED_BRANCH not in again.stdout
        assert snapshot(main) == before
        assert git(main, "status", "--porcelain", "--untracked-files=all") == status

    def test_the_dry_run_says_it_and_changes_nothing(self, tmp_path: Path) -> None:
        main = behind_develop(tmp_path)
        local_work(main)
        before = snapshot(main)
        result = tickets(main, main, "sync", "--dry-run")
        assert result.returncode == 0, result.stderr
        assert (
            f"would fast-forward {SHARED_BRANCH} to {ORIGIN_DEVELOP} in the main checkout (2 commits)" in result.stdout
        )
        assert snapshot(main) == before

    def test_an_uncommitted_change_to_a_file_develop_changed_leaves_it_and_is_reported(self, tmp_path: Path) -> None:
        main = behind_develop(tmp_path)
        write(main, "shared.txt", "the ticket's version\n")
        before = snapshot(main)
        result = tickets(main, main, "sync")
        assert result.returncode == 0, result.stderr
        assert f"{SHARED_BRANCH} left behind {ORIGIN_DEVELOP}" in result.stdout
        assert "shared.txt" in result.stdout
        assert snapshot(main) == before
        assert (main / "shared.txt").read_text(encoding="utf-8") == "the ticket's version\n"

    def test_an_untracked_file_where_develop_adds_one_leaves_it_and_is_reported(self, tmp_path: Path) -> None:
        main = behind_develop(tmp_path)
        write(main, "added.txt", "a ticket's new file\n")
        before = snapshot(main)
        result = tickets(main, main, "sync")
        assert result.returncode == 0, result.stderr
        assert f"{SHARED_BRANCH} left behind {ORIGIN_DEVELOP}" in result.stdout
        assert "added.txt" in result.stdout
        assert snapshot(main) == before
        assert (main / "added.txt").read_text(encoding="utf-8") == "a ticket's new file\n"

    def test_a_branch_with_a_commit_of_its_own_is_left_and_reported(self, tmp_path: Path) -> None:
        main = behind_develop(tmp_path)
        write(main, "own.txt", "committed by a finished ticket\n")
        git(main, "add", "own.txt")
        git(main, "commit", "-q", "-m", "T9.01: own work")
        before = snapshot(main)
        result = tickets(main, main, "sync")
        assert result.returncode == 0, result.stderr
        assert f"{SHARED_BRANCH} left: it holds commits {ORIGIN_DEVELOP} does not have" in result.stdout
        assert snapshot(main) == before

    def test_a_branch_whose_commit_conflicts_with_develop_names_the_finish_that_repairs_it(
        self, tmp_path: Path
    ) -> None:
        main = behind_develop(tmp_path)
        write(main, GRAPH, "the ticket's graph\n")
        git(main, "commit", "-q", "-am", "T9.01: own work")
        before = snapshot(main)
        result = tickets(main, main, "sync")
        assert result.returncode == 0, result.stderr
        assert f"{SHARED_BRANCH} left: its commits conflict with {ORIGIN_DEVELOP} on {GRAPH}" in result.stdout
        assert "python3 .claude/scripts/tickets/ticket_tree.py finish --ticket T9.01" in result.stdout
        assert snapshot(main) == before

    def test_a_graph_both_changed_keeps_its_working_copy(self, tmp_path: Path) -> None:
        main = behind_develop(tmp_path)
        write(main, GRAPH, "the checkout's graph\n")
        result = tickets(main, main, "sync")
        assert result.returncode == 0, result.stderr
        assert f"{SHARED_BRANCH} fast-forwarded to {ORIGIN_DEVELOP}" in result.stdout
        assert f"working copy kept of the graphs {ORIGIN_DEVELOP} redrew too: {GRAPH}" in result.stdout
        assert head_of(main, SHARED_BRANCH) == head_of(main, ORIGIN_DEVELOP)
        assert (main / GRAPH).read_text(encoding="utf-8") == "the checkout's graph\n"
        assert git(main, "status", "--porcelain", "--", GRAPH) == f"M {GRAPH}"

    def test_a_main_checkout_on_another_branch_is_left_silently(self, tmp_path: Path) -> None:
        main = behind_develop(tmp_path)
        git(main, "checkout", "-q", "-b", "feature/elsewhere")
        before = head_of(main, "feature/elsewhere")
        result = tickets(main, main, "sync")
        assert result.returncode == 0, result.stderr
        assert "fast-forward" not in result.stdout
        assert head_of(main, "feature/elsewhere") == before
