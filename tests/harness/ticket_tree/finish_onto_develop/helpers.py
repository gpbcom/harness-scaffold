"""Builders of the tests of a finish that lands on the current ``origin/develop``: a remote, a README folder with its
graph, drawn as when a phase ends, a ticket ready to finish, and a ``develop`` that moves, the graph redrawn or not."""

from __future__ import annotations

# Standard library imports
import subprocess
from pathlib import Path
from typing import Callable, Dict, List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.docs.graph_drawer import GraphDrawer
from bootstrap_harness.docs.readme_sources import ReadmeSources
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.tickets.tree.finish.ticket_finisher import TicketFinisher
from tests.harness.ticket_tree.finish_onto_develop.moving_develop_locks import MovingDevelopLocks
from tests.harness.ticket_tree.helpers import (
    GIT_ENV,
    SHARED_BRANCH,
    TICKET,
    documents_problems,
    environment,
    git,
    make_repo,
    run,
    worker_writes,
)
from tests.harness.tidy_staged.helpers import with_fake_uvx

FOLDER = "pkg"
README = f"{FOLDER}/README.md"
GRAPH = f"{FOLDER}/.graphify/graph.svg"
CODE = f"{FOLDER}/src/main.py"
MINE = f"{FOLDER}/src/mine.py"
THEIRS = f"{FOLDER}/src/theirs.py"
REMOTE = "remote.git"
ORIGIN_DEVELOP = "origin/develop"
CONFLICT_MARKER = "<<<<<<<"


def tools(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Put the stand-in ``uvx`` first on the ``PATH`` and set git's identity, for this process and its children."""
    monkeypatch.setenv("PATH", with_fake_uvx(tmp_path))
    for name, value in GIT_ENV.items():
        monkeypatch.setenv(name, value)


def write(root: Path, files: Dict[str, str]) -> None:
    for name, text in files.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text, encoding="utf-8")


def draw(root: Path) -> None:
    """Draw the graph of the README folder with the stand-in graphify, as ``readmes.py graph --folder pkg`` does."""
    GraphDrawer(ReadmeSources(root)).draw(FOLDER)


def ticket_ready(tmp_path: Path, files: Dict[str, str]) -> Path:
    """Return a main checkout with a remote whose ``develop`` holds ``pkg/`` and its fresh graph, the ticket having
    integrated ``files`` and written its documents, ready to finish."""
    main = make_repo(tmp_path)
    write(main, {README: "# Package\n", CODE: "MAIN = 1\n"})
    draw(main)
    git(main, "add", "-A", FOLDER)
    git(main, "commit", "-q", "-m", "a package with its graph")
    git(tmp_path, "init", "-q", "--bare", "-b", "develop", str(tmp_path / REMOTE))
    git(main, "remote", "add", "origin", str(tmp_path / REMOTE))
    git(main, "push", "-q", "origin", "develop")
    assert run(main, "prepare").returncode == 0
    worker_writes(main, "w1", "K01", files)
    assert run(main, "integrate", "--task", "K01").returncode == 0
    links = " ".join(f"In [`{name}:1`](../../../{name}#L1)." for name in files)
    assert documents_problems(main, links, "") == ""
    return main


def develop_moves(tmp_path: Path, name: str, files: Dict[str, str], redraw: bool = True) -> Callable[[], str]:
    """Return what makes ``develop`` move on the remote: ``files`` committed from another clone, with the graph of
    ``pkg`` redrawn when ``redraw``, as the pull request of a phase's graphs merged on GitHub; it returns the new
    ``develop`` commit."""

    def move() -> str:
        other = tmp_path / name
        git(tmp_path, "clone", "-q", "-b", "develop", str(tmp_path / REMOTE), str(other))
        write(other, files)
        if redraw:
            draw(other)
        git(other, "add", "-A")
        git(other, "commit", "-q", "-m", "a pull request merged on develop")
        git(other, "push", "-q", "origin", "develop")
        return git(other, "rev-parse", "HEAD")

    return move


def finish_while_develop_moves(main: Path, move: Callable[[], str]) -> JsonTypes.Object:
    """Finish the ticket in this process, ``develop`` moving while its locks are rebuilt."""
    notes: List[str] = []
    finisher = TicketFinisher(notes, locks=MovingDevelopLocks(notes, move))
    return finisher.finish(main, TICKET, open_pull_request=False)


def remote_head(tmp_path: Path, branch: str = SHARED_BRANCH) -> str:
    """Return the head of a branch on the remote, or an empty string when the remote has no such branch."""
    listed = git(tmp_path / REMOTE, "for-each-ref", "--format=%(objectname)", f"refs/heads/{branch}")
    return listed.strip()


def merges_cleanly(main: Path, head: str) -> bool:
    """Tell whether ``head`` merges into ``origin/develop`` with no conflict, as GitHub's merge of the pull request."""
    git(main, "fetch", "-q", "origin")
    merged = subprocess.run(
        ["git", "merge-tree", "--write-tree", "--name-only", ORIGIN_DEVELOP, head],
        cwd=main,
        capture_output=True,
        check=False,
        env=environment(),
    )
    return merged.returncode == 0


def published_text(tmp_path: Path, name: str, path: str) -> str:
    """Clone the published shared branch and return a file of it, asserting it holds no conflict marker."""
    clone = tmp_path / name
    git(tmp_path, "clone", "-q", "-b", SHARED_BRANCH, str(tmp_path / REMOTE), str(clone))
    text = (clone / path).read_text(encoding="utf-8")
    assert CONFLICT_MARKER not in text
    return text
