"""``ticket_tree.py refresh --push`` publishes a rebuilt branch whose pull request is open (TKT-5, TKT-25, L-102).

Before it, ``refresh`` rebuilt T4.11's branch of the pull request #358, which GitHub could not update for a conflict in
a generated file, but pushed nothing, ``finish`` no longer applied, and the guard refused a hand push in the ticket's
home: the rebuilt branch could not be published.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

from tests.harness.ticket_tree.helpers import (
    SHARED_BRANCH,
    TICKET,
    fake_gh,
    gh_calls,
    git,
    run,
)
from tests.harness.ticket_tree.refresh.helpers import (
    TICKET_COMMIT_SUBJECT,
    commit_ticket_work,
    develop_moves,
    snapshot,
    tickets_at_work,
)

OWN_BRANCH = f"feature/{TICKET}"


def gh(tmp_path: Path, open_pull_request: bool = True) -> Dict[str, str]:
    return fake_gh(tmp_path / "bin", open_pull_request=open_pull_request, api_fails=False)


def remote_head(tmp_path: Path, branch: str) -> str:
    return git(tmp_path / "remote.git", "rev-parse", branch)


def published_shared_branch(tmp_path: Path) -> Tuple[Path, str]:
    """Return the main checkout whose finished ticket is pushed on the shared branch, and the published head."""
    main, _ = tickets_at_work(tmp_path)
    commit_ticket_work(main, {"committed.txt": "finished ticket\n"})
    git(main, "push", "-q", "-u", "origin", SHARED_BRANCH)
    return main, git(main, "rev-parse", "HEAD")


def published_own_home(tmp_path: Path) -> Tuple[Path, str]:
    """Return a ticket's own home on ``feature/<ID>``, finished and pushed, which GitHub then updated with develop.

    The published head is a merge of ``develop`` into the branch, as GitHub's update-branch made on #358 before the
    conflict, and the home holds only the ticket's commit.
    """
    main, _ = tickets_at_work(tmp_path)
    home = main.parent / f"{main.name}-tickets" / TICKET
    git(main, "worktree", "add", "-q", "-b", OWN_BRANCH, str(home), "origin/develop")
    commit_ticket_work(home, {"committed.txt": "finished ticket\n"})
    git(home, "push", "-q", "-u", "origin", OWN_BRANCH)
    develop_moves(tmp_path, {"harness.txt": "fixed\n"})
    github = tmp_path / "github"
    git(tmp_path, "clone", "-q", "-b", OWN_BRANCH, str(tmp_path / "remote.git"), str(github))
    git(github, "merge", "-q", "--no-edit", "origin/develop")
    git(github, "push", "-q", "origin", OWN_BRANCH)
    git(home, "fetch", "-q", "origin")
    return home, git(home, "rev-parse", f"origin/{OWN_BRANCH}")


class TestTicketTreeRefreshPush:
    def test_the_rebuilt_shared_branch_is_pushed_to_its_open_pull_request(self, tmp_path: Path) -> None:
        main, published = published_shared_branch(tmp_path)
        target = develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        git(main, "fetch", "-q", "origin")
        result = run(main, "refresh", "--push", env=gh(tmp_path))
        assert result.returncode == 0, result.stderr
        head = git(main, "rev-parse", "HEAD")
        assert remote_head(tmp_path, SHARED_BRANCH) == head
        git(main, "merge-base", "--is-ancestor", target, head)
        assert f'"old": "{published}"' in result.stdout
        assert f'"new": "{head}"' in result.stdout
        assert [call for call in gh_calls(tmp_path / "bin") if call[:3] == ["api", "-X", "PATCH"]]
        assert (main / "mine.txt").is_file()

    def test_a_ticket_home_updated_by_github_is_pushed_with_a_lease_on_the_merge(self, tmp_path: Path) -> None:
        home, published = published_own_home(tmp_path)
        result = run(home, "refresh", "--push", env=gh(tmp_path))
        assert result.returncode == 0, result.stderr
        head = git(home, "rev-parse", "HEAD")
        assert remote_head(tmp_path, OWN_BRANCH) == head
        assert f'"old": "{published}"' in result.stdout
        assert git(home, "log", "--format=%s", f"origin/develop..{OWN_BRANCH}") == TICKET_COMMIT_SUBJECT
        assert git(home, "rev-list", "--merges", f"origin/develop..{OWN_BRANCH}") == ""

    def test_run_again_it_pushes_nothing(self, tmp_path: Path) -> None:
        home, _ = published_own_home(tmp_path)
        assert run(home, "refresh", "--push", env=gh(tmp_path)).returncode == 0
        pushed = remote_head(tmp_path, OWN_BRANCH)
        again = run(home, "refresh", "--push", env=gh(tmp_path))
        assert again.returncode == 0, again.stderr
        assert '"pushed": false' in again.stdout
        assert remote_head(tmp_path, OWN_BRANCH) == pushed

    def test_without_push_refresh_still_pushes_nothing(self, tmp_path: Path) -> None:
        home, published = published_own_home(tmp_path)
        result = run(home, "refresh", env=gh(tmp_path))
        assert result.returncode == 0, result.stderr
        assert remote_head(tmp_path, OWN_BRANCH) == published
        assert '"push"' not in result.stdout

    def test_a_remote_branch_moved_since_the_fetch_is_never_overwritten(self, tmp_path: Path) -> None:
        main, _ = published_shared_branch(tmp_path)
        develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        git(main, "fetch", "-q", "origin", "develop")
        someone = tmp_path / "someone"
        git(tmp_path, "clone", "-q", "-b", SHARED_BRANCH, str(tmp_path / "remote.git"), str(someone))
        (someone / "theirs.txt").write_text("pushed since the fetch\n", encoding="utf-8")
        git(someone, "add", "theirs.txt")
        git(someone, "commit", "-q", "-m", "a fix pushed by someone else")
        git(someone, "push", "-q", "origin", SHARED_BRANCH)
        theirs = git(someone, "rev-parse", "HEAD")
        result = run(main, "refresh", "--push", env=gh(tmp_path))
        assert result.returncode == 1
        assert "lease" in result.stderr
        assert remote_head(tmp_path, SHARED_BRANCH) == theirs

    def test_a_branch_never_pushed_is_refused_and_nothing_changes(self, tmp_path: Path) -> None:
        main, _ = tickets_at_work(tmp_path)
        commit_ticket_work(main, {"committed.txt": "finished ticket\n"})
        develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        git(main, "fetch", "-q", "origin")
        before = snapshot(main)
        result = run(main, "refresh", "--push", env=gh(tmp_path))
        assert result.returncode == 1
        assert "never pushed" in result.stderr
        assert snapshot(main) == before

    def test_a_branch_with_no_open_pull_request_is_refused_and_nothing_changes(self, tmp_path: Path) -> None:
        main, published = published_shared_branch(tmp_path)
        develop_moves(tmp_path, {"harness.txt": "fixed\n"})
        git(main, "fetch", "-q", "origin")
        before = snapshot(main)
        result = run(main, "refresh", "--push", env=gh(tmp_path, open_pull_request=False))
        assert result.returncode == 1
        assert "No pull request" in result.stderr
        assert snapshot(main) == before
        assert remote_head(tmp_path, SHARED_BRANCH) == published

    def test_another_branch_is_refused(self, tmp_path: Path) -> None:
        main, _ = published_shared_branch(tmp_path)
        git(main, "checkout", "-q", "-b", "feature/something-else")
        result = run(main, "refresh", "--push", env=gh(tmp_path))
        assert result.returncode == 1
        assert SHARED_BRANCH in result.stderr
        assert OWN_BRANCH in result.stderr
