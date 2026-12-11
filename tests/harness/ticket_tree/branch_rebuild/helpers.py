"""Repositories for the tests of ``BranchRebuild`` and ``SharedBranch.move_to``: a main checkout with its remote."""

from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from tests.harness.ticket_tree.helpers import OTHER, add_ticket, git, make_repo, run

TARGET_ONLY = "only-target.txt"
OWN_FILE = "own.txt"
OTHER_WORK = "other-ticket.txt"
OWN_SUBJECT = "T9.01: a finished task"
OWN_BODY = "The body of the commit.\n\nCo-Authored-By: Claude <noreply@example.com>"
OWN_AUTHOR = "Ann Author <ann@example.com>"


def main_with_remote(tmp_path: Path, tracked: Optional[Dict[str, str]] = None) -> Path:
    """Return a main checkout with a bare ``remote.git`` holding ``develop``, then ``prepare`` run on it."""
    main = make_repo(tmp_path)
    if tracked:
        for name, text in tracked.items():
            (main / name).parent.mkdir(parents=True, exist_ok=True)
            (main / name).write_text(text, encoding="utf-8")
        git(main, "add", "--", *tracked)
        git(main, "commit", "-q", "-m", "the files the tests change")
    git(tmp_path, "init", "-q", "--bare", "-b", "develop", str(tmp_path / "remote.git"))
    git(main, "remote", "add", "origin", str(tmp_path / "remote.git"))
    git(main, "push", "-q", "origin", "develop")
    assert run(main, "prepare").returncode == 0
    return main


def with_other_ticket(main: Path) -> None:
    """Start a second ticket and leave one more uncommitted file, as running tickets do."""
    add_ticket(main, OTHER)
    assert run(main, "prepare", ticket=OTHER).returncode == 0
    (main / OTHER_WORK).write_text("the other ticket's work\n", encoding="utf-8")


def develop_moves(tmp_path: Path, files: Dict[str, str]) -> str:
    """Commit ``files`` on develop in another clone, push it, and return the new develop commit."""
    other = tmp_path / "other"
    if other.exists():
        git(other, "pull", "-q", "origin", "develop")
    else:
        git(tmp_path, "clone", "-q", "-b", "develop", str(tmp_path / "remote.git"), str(other))
    for name, text in files.items():
        (other / name).parent.mkdir(parents=True, exist_ok=True)
        (other / name).write_text(text, encoding="utf-8")
    git(other, "add", "-A")
    git(other, "commit", "-q", "-m", "a harness fix on develop")
    git(other, "push", "-q", "origin", "develop")
    return git(other, "rev-parse", "HEAD")


def commit_own(main: Path, files: Dict[str, str], subject: str = OWN_SUBJECT) -> str:
    """Commit ``files`` on the shared branch with a body, a co-author line and another author, and return the sha."""
    for name, text in files.items():
        (main / name).parent.mkdir(parents=True, exist_ok=True)
        (main / name).write_text(text, encoding="utf-8")
    git(main, "add", "--", *files)
    git(main, "commit", "-q", "--author", OWN_AUTHOR, "-m", subject, "-m", OWN_BODY)
    return git(main, "rev-parse", "HEAD")


def fetch(main: Path) -> str:
    """Fetch ``origin`` and return ``origin/develop``."""
    git(main, "fetch", "-q", "origin")
    return git(main, "rev-parse", "origin/develop")


def snapshot(main: Path) -> List[str]:
    """Return what a refused call must leave as it was: HEAD, the branch, the status and the worktree list."""
    return [
        git(main, "rev-parse", "HEAD"),
        git(main, "rev-parse", "--abbrev-ref", "HEAD"),
        git(main, "status", "--porcelain", "--untracked-files=all"),
        git(main, "diff", "HEAD"),
        git(main, "worktree", "list", "--porcelain"),
    ]


def rebuild_folders(main: Path) -> List[Path]:
    """Return the temporary rebuild folders left beside the main checkout."""
    return sorted(main.parent.glob(f"{main.name}-rebuild-*"))
