from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, Optional, Tuple

# First-party imports
from tests.harness.ticket_tree.helpers import TICKET, git, make_repo, run

SHARED_FILE = "shared.txt"
SHARED_BASE = "one\ntwo\nthree\n"
TICKET_COMMIT_SUBJECT = f"{TICKET}: A finished ticket not merged yet"


def tickets_at_work(tmp_path: Path, tracked: Optional[Dict[str, str]] = None) -> Tuple[Path, str]:
    """Return a main checkout on the shared branch, from origin/develop, with the ticket's uncommitted work."""
    main = make_repo(tmp_path)
    files = {SHARED_FILE: SHARED_BASE, **(tracked or {})}
    for name, text in files.items():
        (main / name).parent.mkdir(parents=True, exist_ok=True)
        (main / name).write_text(text, encoding="utf-8")
        git(main, "add", name)
    git(main, "commit", "-q", "-m", "the files the tests change later")
    git(tmp_path, "init", "-q", "--bare", "-b", "develop", str(tmp_path / "remote.git"))
    git(main, "remote", "add", "origin", str(tmp_path / "remote.git"))
    git(main, "push", "-q", "origin", "develop")
    assert run(main, "prepare").returncode == 0
    (main / "a.txt").write_text("A\nb\nc\n", encoding="utf-8")
    (main / "mine.txt").write_text("the ticket's new file\n", encoding="utf-8")
    return main, git(main, "rev-parse", "HEAD")


def develop_moves(tmp_path: Path, files: Dict[str, str]) -> str:
    """Commit ``files`` on develop in another clone, push it, and return the new develop commit."""
    other = tmp_path / "other"
    git(tmp_path, "clone", "-q", "-b", "develop", str(tmp_path / "remote.git"), str(other))
    for name, text in files.items():
        (other / name).parent.mkdir(parents=True, exist_ok=True)
        (other / name).write_text(text, encoding="utf-8")
    git(other, "add", "-A")
    git(other, "commit", "-q", "-m", "a harness fix on develop")
    git(other, "push", "-q", "origin", "develop")
    return git(other, "rev-parse", "HEAD")


def commit_ticket_work(main: Path, files: Dict[str, str]) -> str:
    """Commit ``files`` on the shared branch only, as a finished ticket not merged yet, and return the commit."""
    for name, text in files.items():
        (main / name).parent.mkdir(parents=True, exist_ok=True)
        (main / name).write_text(text, encoding="utf-8")
        git(main, "add", name)
    git(main, "commit", "-q", "-m", TICKET_COMMIT_SUBJECT, "-m", "Its body.")
    return git(main, "rev-parse", "HEAD")


def snapshot(main: Path) -> Tuple[str, str]:
    """Return HEAD and the porcelain status, to compare before and after a command that must change nothing."""
    return git(main, "rev-parse", "HEAD"), git(main, "status", "--porcelain", "--untracked-files=all")
