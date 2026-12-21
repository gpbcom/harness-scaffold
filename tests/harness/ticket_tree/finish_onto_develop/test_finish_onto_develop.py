"""``finish`` never publishes a commit that does not merge onto the current ``origin/develop`` (TKT-5, L-121).

T5.22's finish checked ``origin/develop`` first, then drew its graphs for 21 minutes while #388 and #389 merged: its
commit sat on the old ``develop``, and its pull request #390 conflicted on three graphs, which GitHub cannot merge. A
ticket now commits no graph (TKT-29, L-144), so a graph ``develop`` redrew meanwhile is ``develop``'s alone.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from tests.harness.ticket_tree.finish_onto_develop.helpers import (
    CODE,
    GRAPH,
    MINE,
    THEIRS,
    develop_moves,
    finish_while_develop_moves,
    merges_cleanly,
    published_text,
    remote_head,
    ticket_ready,
    tools,
)
from tests.harness.ticket_tree.helpers import SHARED_BRANCH, TICKET, TICKET_TITLE, git, state_path


class TestFinishOntoDevelop:
    def test_a_develop_that_moves_during_the_finish_gets_the_commit_on_top_of_it(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        tools(tmp_path, monkeypatch)
        main = ticket_ready(tmp_path, {MINE: "MINE = 1\n"})
        move = develop_moves(tmp_path, "other", {"harness.txt": "fixed\n"}, redraw=False)
        result = finish_while_develop_moves(main, move)
        target = remote_head(tmp_path, "develop")
        head = git(main, "rev-parse", SHARED_BRANCH)
        assert "develop_moved" in result
        assert git(main, "rev-parse", f"{SHARED_BRANCH}^") == target
        assert git(main, "log", "--format=%s", f"{target}..{SHARED_BRANCH}").splitlines() == [TICKET_TITLE]
        assert remote_head(tmp_path) == head
        assert merges_cleanly(main, head)
        assert (main / "harness.txt").read_text(encoding="utf-8") == "fixed\n"

    def test_a_graph_develop_redrew_meanwhile_stays_develop_s_and_the_commit_holds_none(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        tools(tmp_path, monkeypatch)
        main = ticket_ready(tmp_path, {MINE: "MINE = 1\n"})
        move = develop_moves(tmp_path, "other", {THEIRS: "THEIRS = 1\n"})
        finish_while_develop_moves(main, move)
        head = git(main, "rev-parse", SHARED_BRANCH)
        assert git(main, "rev-parse", f"{SHARED_BRANCH}^") == remote_head(tmp_path, "develop")
        committed = git(main, "show", "--name-only", "--format=", head).splitlines()
        assert MINE in committed
        assert GRAPH not in committed
        assert remote_head(tmp_path) == head
        assert merges_cleanly(main, head)
        assert published_text(tmp_path, "published", GRAPH).strip() == git(main, "show", f"origin/develop:{GRAPH}")

    def test_a_source_file_both_sides_changed_stops_the_finish_and_publishes_nothing(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        tools(tmp_path, monkeypatch)
        main = ticket_ready(tmp_path, {CODE: "MAIN = 2\n"})
        move = develop_moves(tmp_path, "other", {CODE: "MAIN = 3\n"})
        with pytest.raises(SETicketTreeError, match=CODE) as refused:
            finish_while_develop_moves(main, move)
        assert "nothing was published" in str(refused.value)
        assert f"finish --ticket {TICKET}" in str(refused.value)
        assert remote_head(tmp_path) == ""
        assert state_path(main, TICKET).exists()
        assert (main / CODE).read_text(encoding="utf-8") == "MAIN = 2\n"
