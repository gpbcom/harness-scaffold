"""A published ``feature/tickets`` that no longer merges onto ``origin/develop`` is repaired by running ``finish``
again (TKT-5, TKT-25, L-121): its commits are rebuilt on ``develop``, a README both sides added lines to merged with
both, and the branch pushed with a lease on the head the remote had, never over a commit someone else pushed since."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.harness.ticket_tree.finish_onto_develop.helpers import (
    MINE,
    README,
    THEIRS,
    develop_moves,
    merges_cleanly,
    published_text,
    remote_head,
    ticket_ready,
    tools,
)
from tests.harness.ticket_tree.helpers import SHARED_BRANCH, TICKET_TITLE, fake_gh, git, run

PACKAGE = "# Package\n"
MINE_LINE = "\nThe ticket's line.\n"
THEIRS_LINE = "\nDevelop's line.\n"


def published_and_conflicting(tmp_path: Path) -> Path:
    """Return a main checkout whose finished ticket was published, then ``develop`` added a line where the ticket added
    one to the same README."""
    main = ticket_ready(tmp_path, {MINE: "MINE = 1\n", README: f"{PACKAGE}{MINE_LINE}"})
    first = run(main, "finish", "--no-pull-request")
    assert first.returncode == 0, first.stderr
    develop_moves(tmp_path, "other", {THEIRS: "THEIRS = 1\n", README: f"{PACKAGE}{THEIRS_LINE}"})()
    assert not merges_cleanly(main, remote_head(tmp_path))
    return main


class TestFinishRepublish:
    def test_a_published_branch_that_conflicts_with_develop_is_rebuilt_and_pushed_by_the_next_finish(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        tools(tmp_path, monkeypatch)
        main = published_and_conflicting(tmp_path)
        published = remote_head(tmp_path)
        again = run(main, "finish", env=fake_gh(tmp_path / "bin", open_pull_request=True, api_fails=False))
        assert again.returncode == 0, again.stderr
        head = git(main, "rev-parse", SHARED_BRANCH)
        assert remote_head(tmp_path) == head
        assert f'"old": "{published}"' in again.stdout
        assert git(main, "rev-parse", f"{SHARED_BRANCH}^") == remote_head(tmp_path, "develop")
        assert git(main, "log", "--format=%s", f"origin/develop..{SHARED_BRANCH}").splitlines() == [TICKET_TITLE]
        assert merges_cleanly(main, head)
        lines = [line for line in published_text(tmp_path, "published", README).splitlines() if line]
        assert lines == [line for line in f"{PACKAGE}{THEIRS_LINE}{MINE_LINE}".splitlines() if line]

    def test_a_commit_pushed_since_the_last_fetch_is_never_overwritten(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        tools(tmp_path, monkeypatch)
        main = published_and_conflicting(tmp_path)
        elsewhere = tmp_path / "elsewhere"
        git(tmp_path, "clone", "-q", "-b", SHARED_BRANCH, str(tmp_path / "remote.git"), str(elsewhere))
        (elsewhere / "pushed.txt").write_text("pushed from another machine\n", encoding="utf-8")
        git(elsewhere, "add", "pushed.txt")
        git(elsewhere, "commit", "-q", "-m", "T9.03: pushed from another machine")
        git(elsewhere, "push", "-q", "origin", SHARED_BRANCH)
        theirs = remote_head(tmp_path)
        again = run(main, "finish", "--no-pull-request")
        assert again.returncode != 0
        assert "lease" in again.stderr
        assert remote_head(tmp_path) == theirs
