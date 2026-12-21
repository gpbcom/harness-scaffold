"""No ticket run draws, applies or commits a README graph: the graphs are drawn only when a phase ends (TKT-29, L-144).

Until 2026-12-21 ``integrate`` applied a worker's graph, ``finish``, ``refresh``, ``checks.py`` and the pre-commit step
redrew the stale graph of every README folder above a ticket's changes, and ``finish`` committed it. Every ticket home
held stray ``.graphify/graph.svg`` edits, the README paragraphs naming a graph's most connected nodes conflicted between
the tickets running at once, and a refresh held ``finish.lock`` more than 100 minutes drawing graphs (L-142).
"""

from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from bootstrap_harness.tickets.tree.finish.ticket_finisher import TicketFinisher
from bootstrap_harness.tickets.tree.rebuild.branch_rebuild import BranchRebuild
from tests.harness.ticket_tree.finish_onto_develop.helpers import (
    FOLDER,
    GRAPH,
    MINE,
    REMOTE,
    THEIRS,
    develop_moves,
    remote_head,
    tools,
    write,
)
from tests.harness.ticket_tree.finish_onto_develop.helpers import draw as draw_the_graph
from tests.harness.ticket_tree.helpers import (
    SHARED_BRANCH,
    TICKET,
    documents_problems,
    git,
    make_repo,
    run,
    run_json,
    worker_writes,
)
from tests.harness.tidy_staged.helpers import UVX_LOG, uvx_runs

README = f"{FOLDER}/README.md"
STRAY = '<?xml version="1.0"?>\n<!-- a graph a ticket drew by hand -->\n<svg></svg>\n'


def committed(main: Path, commit: str = SHARED_BRANCH) -> List[str]:
    """Return the files a commit changes."""
    return git(main, "show", "--name-only", "--format=", commit).splitlines()


def a_ticket_with_a_graph_handed_off(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Return a main checkout whose ``develop`` holds ``pkg/`` and its graph, the ticket having integrated a worker's
    code and an edit of that graph, with its documents written and ``uvx`` logging every run from now on."""
    tools(tmp_path, monkeypatch)
    main = make_repo(tmp_path)
    write(main, {README: "# Package\n", f"{FOLDER}/src/main.py": "MAIN = 1\n"})
    draw_the_graph(main)
    git(main, "add", "-A", FOLDER)
    git(main, "commit", "-q", "-m", "a package with its graph")
    git(tmp_path, "init", "-q", "--bare", "-b", "develop", str(tmp_path / REMOTE))
    git(main, "remote", "add", "origin", str(tmp_path / REMOTE))
    git(main, "push", "-q", "origin", "develop")
    assert run(main, "prepare").returncode == 0
    worker_writes(main, "w1", "K01", {MINE: "MINE = 1\n", GRAPH: STRAY})
    assert run_json(main, "integrate", "--task", "K01")["integrated"] == ["K01"]
    assert documents_problems(main, f"In [`{MINE}:1`](../../../{MINE}#L1).", "") == ""
    monkeypatch.setenv(UVX_LOG, str(tmp_path / "uvx.log"))
    return main


class TestNoGraphInATicket:
    def test_integrate_never_applies_a_graph_a_worker_drew(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_ticket_with_a_graph_handed_off(tmp_path, monkeypatch)
        assert (main / MINE).is_file()
        assert (main / GRAPH).read_text(encoding="utf-8") != STRAY
        assert git(main, "status", "--porcelain", "--", GRAPH) == ""

    def test_a_finish_draws_no_graph_and_commits_none(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        main = a_ticket_with_a_graph_handed_off(tmp_path, monkeypatch)
        before = git(main, "show", f"HEAD:{GRAPH}")
        write(main, {GRAPH: STRAY})
        TicketFinisher([]).finish(main, TICKET, open_pull_request=False)
        assert uvx_runs(tmp_path / "uvx.log") == [], "a finish drew a graph"
        assert MINE in committed(main)
        assert GRAPH not in committed(main)
        assert git(main, "show", f"{SHARED_BRANCH}:{GRAPH}") == before
        assert (main / GRAPH).read_text(encoding="utf-8") == STRAY
        assert remote_head(tmp_path) == git(main, "rev-parse", SHARED_BRANCH)

    def test_a_stray_graph_under_a_folder_the_ticket_owns_is_left_uncommitted(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_ticket_with_a_graph_handed_off(tmp_path, monkeypatch)
        assert run(main, "track", "--path", FOLDER, "--path", GRAPH).returncode == 0
        write(main, {GRAPH: STRAY})
        TicketFinisher([]).finish(main, TICKET, open_pull_request=False)
        assert uvx_runs(tmp_path / "uvx.log") == []
        assert MINE in committed(main)
        assert GRAPH not in committed(main)
        assert git(main, "status", "--porcelain", "--", GRAPH) == f"M {GRAPH}"

    def test_a_finish_behind_develop_takes_develop_s_graph_and_draws_none(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_ticket_with_a_graph_handed_off(tmp_path, monkeypatch)
        monkeypatch.delenv(UVX_LOG)
        develop_moves(tmp_path, "other", {THEIRS: "THEIRS = 1\n"})()
        theirs = git(tmp_path / "other", "show", f"HEAD:{GRAPH}")
        monkeypatch.setenv(UVX_LOG, str(tmp_path / "uvx.log"))
        TicketFinisher([]).finish(main, TICKET, open_pull_request=False)
        assert uvx_runs(tmp_path / "uvx.log") == [], "a finish behind develop drew a graph"
        assert git(main, "rev-parse", f"{SHARED_BRANCH}^") == remote_head(tmp_path, "develop")
        assert GRAPH not in committed(main)
        assert git(main, "show", f"{SHARED_BRANCH}:{GRAPH}") == theirs

    def test_a_refresh_draws_no_graph_and_its_replayed_commit_holds_none(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        main = a_ticket_with_a_graph_handed_off(tmp_path, monkeypatch)
        git(main, "add", MINE)
        git(main, "commit", "-q", "-m", f"{TICKET}: A finished ticket not merged yet")
        monkeypatch.delenv(UVX_LOG)
        develop_moves(tmp_path, "other", {THEIRS: "THEIRS = 1\n"})()
        monkeypatch.setenv(UVX_LOG, str(tmp_path / "uvx.log"))
        result = BranchRebuild([]).refresh(main)
        assert uvx_runs(tmp_path / "uvx.log") == [], "a refresh drew a graph"
        assert result["onto"] == remote_head(tmp_path, "develop")
        assert committed(main, "HEAD") == [MINE]
