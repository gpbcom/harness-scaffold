"""A checkout that follows develop gets each file with the mode develop gives it (TKT-5, TKT-16).

``SharedBranch.move_to`` wrote develop's new files with ``write_bytes``, so a script develop added as executable
(``packaging/install/install.sh`` of T9.05) reached T6.09's and T3.11's homes as an ordinary file, and T6.09's
``finish`` committed ``100755 -> 100644`` for a file it never changed (#471).
"""

from __future__ import annotations

import os
import stat
from pathlib import Path

from tests.harness.ticket_tree.helpers import git, make_repo, run, run_json

SCRIPT = "packaging/install/install.sh"


def a_checkout_at_work(tmp_path: Path) -> Path:
    """Return a main checkout on the shared branch, from origin/develop, with a ticket at work."""
    main = make_repo(tmp_path)
    git(tmp_path, "init", "-q", "--bare", "-b", "develop", str(tmp_path / "remote.git"))
    git(main, "remote", "add", "origin", str(tmp_path / "remote.git"))
    git(main, "push", "-q", "origin", "develop")
    assert run(main, "prepare").returncode == 0
    (main / "mine.txt").write_text("the ticket's new file\n", encoding="utf-8")
    return main


def develop_commits(tmp_path: Path, name: str, text: str, mode: int) -> str:
    """Commit ``name`` with ``text`` and ``mode`` on develop in another clone, push it, and return the commit."""
    other = tmp_path / "other"
    if not other.exists():
        git(tmp_path, "clone", "-q", "-b", "develop", str(tmp_path / "remote.git"), str(other))
    (other / name).parent.mkdir(parents=True, exist_ok=True)
    (other / name).write_text(text, encoding="utf-8")
    os.chmod(other / name, mode)
    git(other, "add", "-A")
    git(other, "commit", "-q", "-m", f"develop changes {name}")
    git(other, "push", "-q", "origin", "develop")
    return git(other, "rev-parse", "HEAD")


def executable(path: Path) -> bool:
    return bool(path.stat().st_mode & stat.S_IXUSR)


class TestFollowModes:
    def test_a_script_develop_adds_as_executable_is_executable_in_the_checkout(self, tmp_path: Path) -> None:
        main = a_checkout_at_work(tmp_path)
        develop_commits(tmp_path, SCRIPT, "#!/bin/sh\necho hi\n", 0o755)
        assert run_json(main, "follow-develop")["moved"] is True
        assert executable(main / SCRIPT)
        assert git(main, "status", "--porcelain", "--", SCRIPT) == ""

    def test_a_file_develop_makes_executable_becomes_executable(self, tmp_path: Path) -> None:
        main = a_checkout_at_work(tmp_path)
        develop_commits(tmp_path, SCRIPT, "#!/bin/sh\n", 0o644)
        assert run_json(main, "follow-develop")["moved"] is True
        assert not executable(main / SCRIPT)
        develop_commits(tmp_path, SCRIPT, "#!/bin/sh\n", 0o755)
        assert run_json(main, "follow-develop")["moved"] is True
        assert executable(main / SCRIPT)
        assert git(main, "status", "--porcelain", "--", SCRIPT) == ""

    def test_an_ordinary_file_develop_adds_stays_ordinary(self, tmp_path: Path) -> None:
        main = a_checkout_at_work(tmp_path)
        develop_commits(tmp_path, "notes.txt", "plain\n", 0o644)
        assert run_json(main, "follow-develop")["moved"] is True
        assert not executable(main / "notes.txt")
        assert git(main, "status", "--porcelain", "--", "notes.txt") == ""
