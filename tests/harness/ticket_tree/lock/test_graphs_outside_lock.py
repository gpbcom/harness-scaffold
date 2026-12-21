"""A ``finish`` or a ``refresh`` in the main checkout draws its graphs before it takes ``finish.lock`` (TKT-16, L-142).

On 2026-12-21 T3.10's ``refresh --push`` held ``<git common dir>/erp/finish.lock`` for more than 100 minutes, drawing
its README graphs one folder after another, about a minute each, while the finish of T7.04 waited behind it. Under
the lock a graph is now written from the one drawn before it, from the same sources, never drawn again.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List

import pytest

from bootstrap_harness.tickets.tree.finish.ticket_finisher import TicketFinisher
from bootstrap_harness.tickets.tree.rebuild.branch_rebuild import BranchRebuild
from tests.harness.ticket_tree.finish_onto_develop.helpers import (
    FOLDER,
    GRAPH,
    MINE,
    THEIRS,
    develop_moves,
    published_graph_problems,
    remote_head,
    ticket_ready,
)
from tests.harness.ticket_tree.helpers import GIT_ENV, SHARED_BRANCH, TICKET, git
from tests.harness.tidy_staged.helpers import fake_uvx, graph_problems

LOCK_ENV = "FAKE_UVX_LOCK"
LOG_ENV = "FAKE_UVX_LOG"
DRAWER_ENV = "FAKE_UVX_DRAWER"
FREE = "free"
HELD = "held"
# A stand-in for ``uvx``, put first on the ``PATH``: it writes whether ``finish.lock`` is held by another open file
# while graphify runs, then draws as the stand-in graphify of ``tests/harness/tidy_staged/helpers.py`` does.
LOCK_WATCHING_UVX = f"""#!{sys.executable}
import fcntl, os, pathlib, subprocess, sys
lock = pathlib.Path(os.environ["{LOCK_ENV}"])
state = "{FREE}"
if lock.is_file():
    with lock.open("a", encoding="utf-8") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            fcntl.flock(handle, fcntl.LOCK_UN)
        except BlockingIOError:
            state = "{HELD}"
with open(os.environ["{LOG_ENV}"], "a", encoding="utf-8") as log:
    log.write(state + "\\n")
sys.exit(subprocess.run([os.environ["{DRAWER_ENV}"], *sys.argv[1:]], check=False).returncode)
"""


def watch_the_lock(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Put the lock-watching ``uvx`` first on the ``PATH`` and return the log it writes, one line per graphify run."""
    tools = tmp_path / "watching-tools"
    tools.mkdir()
    (tools / "uvx").write_text(LOCK_WATCHING_UVX, encoding="utf-8")
    (tools / "uvx").chmod(0o755)
    monkeypatch.setenv(DRAWER_ENV, str(fake_uvx(tmp_path) / "uvx"))
    monkeypatch.setenv(LOCK_ENV, str(tmp_path / "main" / ".git" / "erp" / "finish.lock"))
    monkeypatch.setenv(LOG_ENV, str(tmp_path / "graphify.log"))
    monkeypatch.setenv("PATH", f"{tools}{os.pathsep}{os.environ['PATH']}")
    for name, value in GIT_ENV.items():
        monkeypatch.setenv(name, value)
    return tmp_path / "graphify.log"


def runs(log: Path) -> List[str]:
    """Return, for each graphify run since the log was last cleared, whether ``finish.lock`` was held."""
    return log.read_text(encoding="utf-8").split() if log.is_file() else []


class TestGraphsOutsideLock:
    def test_a_finish_in_the_main_checkout_draws_its_graph_before_it_takes_the_lock(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        log = watch_the_lock(tmp_path, monkeypatch)
        main = ticket_ready(tmp_path, {MINE: "MINE = 1\n"})
        log.unlink(missing_ok=True)
        TicketFinisher([]).finish(main, TICKET, open_pull_request=False)
        assert runs(log) == [FREE, FREE], "the graph was drawn under finish.lock, or drawn twice"
        head = git(main, "rev-parse", SHARED_BRANCH)
        assert GRAPH in git(main, "show", "--name-only", "--format=", head).splitlines()
        assert remote_head(tmp_path) == head
        assert published_graph_problems(tmp_path, "published") == []

    def test_a_finish_behind_develop_draws_its_graph_on_the_rebuilt_head_before_the_lock(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        log = watch_the_lock(tmp_path, monkeypatch)
        main = ticket_ready(tmp_path, {MINE: "MINE = 1\n"})
        develop_moves(tmp_path, "other", {THEIRS: "THEIRS = 1\n"})()
        log.unlink(missing_ok=True)
        TicketFinisher([]).finish(main, TICKET, open_pull_request=False)
        assert runs(log) == [FREE, FREE], "the graph was drawn under finish.lock, or drawn twice"
        head = git(main, "rev-parse", SHARED_BRANCH)
        assert git(main, "rev-parse", f"{SHARED_BRANCH}^") == remote_head(tmp_path, "develop")
        assert GRAPH in git(main, "show", "--name-only", "--format=", head).splitlines()
        assert published_graph_problems(tmp_path, "published") == []

    def test_a_refresh_in_the_main_checkout_draws_the_graphs_of_its_rebuild_before_it_takes_the_lock(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        log = watch_the_lock(tmp_path, monkeypatch)
        main = ticket_ready(tmp_path, {MINE: "MINE = 1\n"})
        git(main, "add", MINE)
        git(main, "commit", "-q", "-m", f"{TICKET}: A finished ticket not merged yet")
        develop_moves(tmp_path, "other", {THEIRS: "THEIRS = 1\n"})()
        log.unlink(missing_ok=True)
        result = BranchRebuild([]).refresh(main)
        assert runs(log) == [FREE, FREE], "the graph was drawn under finish.lock, or drawn twice"
        assert result["onto"] == remote_head(tmp_path, "develop")
        assert git(main, "rev-parse", "HEAD^") == remote_head(tmp_path, "develop")
        assert GRAPH in git(main, "show", "--name-only", "--format=", "HEAD").splitlines()
        assert graph_problems(main, FOLDER) == []
