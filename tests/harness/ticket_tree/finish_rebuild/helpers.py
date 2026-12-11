"""Builders of the ``finish`` rebuild tests: a remote, a develop that moves, and tickets ready to finish."""

from __future__ import annotations

# Standard library imports
import json
import subprocess
from pathlib import Path
from typing import Dict

# First-party imports
from tests.harness.ticket_tree.helpers import (
    OTHER,
    TICKET,
    add_ticket,
    documents_problems,
    environment,
    git,
    make_repo,
    run,
    state_path,
    worker_writes,
)

MINE = "src/mine.py"
THEIRS = "src/theirs.py"
MINE_EXPLAIN = "In [`src/mine.py:1`](../../../src/mine.py#L1)."
THEIRS_EXPLAIN = (
    "# Explain\n\nIn [`src/theirs.py:1`](../../../src/theirs.py#L1).\n\n<!-- changes -->\n<!-- /changes -->\n"
)
UV_LOCK = "uv.lock"
UV_ROOT = (
    '[project]\nname = "root"\nversion = "0.1.0"\nrequires-python = ">=3.13"\ndependencies = []\n\n'
    '[tool.uv]\npackage = false\n\n[tool.uv.workspace]\nmembers = ["pkgs/*"]\n'
)


def uv_member(name: str) -> str:
    return f'[project]\nname = "{name}"\nversion = "0.1.0"\nrequires-python = ">=3.13"\ndependencies = []\n'


def uv_lock(cwd: Path) -> None:
    """Rebuild ``uv.lock`` of ``cwd`` offline, as the lock tests of ``finish`` do."""
    env = {**environment(), "UV_OFFLINE": "1"}
    subprocess.run(["uv", "lock"], cwd=cwd, check=True, capture_output=True, env=env)


def with_remote(tmp_path: Path, main: Path) -> Path:
    remote = tmp_path / "remote.git"
    git(tmp_path, "init", "--bare", "-b", "develop", str(remote))
    git(main, "remote", "add", "origin", str(remote))
    git(main, "push", "origin", "develop")
    return remote


def other_clone(tmp_path: Path, name: str) -> Path:
    """Clone the remote's develop into ``tmp_path / name``."""
    other = tmp_path / name
    git(tmp_path, "clone", "-q", "-b", "develop", str(tmp_path / "remote.git"), str(other))
    return other


def develop_moves(tmp_path: Path, files: Dict[str, str], name: str = "other") -> str:
    """Commit ``files`` on develop in another clone, push it, and return the new develop commit."""
    other = other_clone(tmp_path, name)
    for relative, text in files.items():
        (other / relative).parent.mkdir(parents=True, exist_ok=True)
        (other / relative).write_text(text, encoding="utf-8")
    git(other, "add", "-A")
    git(other, "commit", "-q", "-m", "a harness fix on develop")
    git(other, "push", "-q", "origin", "develop")
    return git(other, "rev-parse", "HEAD")


def ticket_ready(tmp_path: Path) -> Path:
    """Return a checkout with a remote and the ticket integrated and documented, ready to finish."""
    main = make_repo(tmp_path)
    with_remote(tmp_path, main)
    assert run(main, "prepare").returncode == 0
    worker_writes(main, "w1", "K01", {MINE: "x = 1\n"})
    assert run(main, "integrate", "--task", "K01").returncode == 0
    assert documents_problems(main, MINE_EXPLAIN, "") == ""
    return main


def two_tickets_ready(tmp_path: Path) -> Path:
    """Return a checkout with a remote and two open tickets, each with one integrated file of its own."""
    main = make_repo(tmp_path)
    with_remote(tmp_path, main)
    add_ticket(main, OTHER)
    assert run(main, "prepare").returncode == 0
    assert run(main, "prepare", ticket=OTHER).returncode == 0
    worker_writes(main, "w1", "K01", {MINE: "x = 1\n"})
    assert run(main, "integrate", "--task", "K01").returncode == 0
    worker_writes(main, "w2", "K01", {THEIRS: "y = 2\n"}, ticket=OTHER)
    assert run(main, "integrate", "--task", "K01", ticket=OTHER).returncode == 0
    assert documents_problems(main, MINE_EXPLAIN, "") == ""
    return main


def uv_workspace_ready(tmp_path: Path) -> Path:
    """Return a checkout whose develop holds a uv workspace with a lock, the ticket adding ``pkgs/b`` and its lock."""
    main = make_repo(tmp_path)
    for relative, text in {"pyproject.toml": UV_ROOT, "pkgs/a/pyproject.toml": uv_member("a")}.items():
        (main / relative).parent.mkdir(parents=True, exist_ok=True)
        (main / relative).write_text(text, encoding="utf-8")
    uv_lock(main)
    git(main, "add", "pyproject.toml", "pkgs", UV_LOCK)
    git(main, "commit", "-q", "-m", "workspace")
    with_remote(tmp_path, main)
    assert run(main, "prepare").returncode == 0
    (main / "pkgs" / "b").mkdir(parents=True)
    (main / "pkgs" / "b" / "pyproject.toml").write_text(uv_member("b"), encoding="utf-8")
    uv_lock(main)
    path = state_path(main, TICKET)
    state = json.loads(path.read_text(encoding="utf-8"))
    state["paths"] = sorted({*state.get("paths", []), "pkgs/b/", UV_LOCK})
    path.write_text(json.dumps(state), encoding="utf-8")
    assert documents_problems(main, "", "") == ""
    return main


def develop_adds_a_package(tmp_path: Path) -> str:
    """Add ``pkgs/d`` to the workspace on develop, with its own lock and a changed root ``pyproject.toml``."""
    other = other_clone(tmp_path, "other")
    (other / "pkgs" / "d").mkdir(parents=True)
    (other / "pkgs" / "d" / "pyproject.toml").write_text(uv_member("d"), encoding="utf-8")
    (other / "pyproject.toml").write_text(UV_ROOT + "\n# changed on develop\n", encoding="utf-8")
    uv_lock(other)
    git(other, "add", "-A")
    git(other, "commit", "-q", "-m", "develop adds a package")
    git(other, "push", "-q", "origin", "develop")
    return git(other, "rev-parse", "HEAD")
