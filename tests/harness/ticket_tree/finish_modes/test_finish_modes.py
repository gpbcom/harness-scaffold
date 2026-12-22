"""``finish`` commits a rebuilt, formatted or redrawn file with the mode its index entry has (TKT-5).

``DerivedFiles.refresh`` formats a ticket's Python files at ``finish``, and their new bytes are committed through
``contents``: an executable script must stay executable, and a new file gets the ordinary mode.
"""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from bootstrap_harness.tickets.tree.finish.ticket_finisher import TicketFinisher


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True).stdout


def a_repository(tmp_path: Path) -> Path:
    root = tmp_path / "home"
    root.mkdir()
    git(root, "init", "-q", "-b", "feature/tickets")
    git(root, "config", "user.name", "Ada")
    git(root, "config", "user.email", "ada@example.org")
    script = root / "tool.py"
    script.write_text("print( 1 )\n", encoding="utf-8")
    os.chmod(script, 0o755)
    git(root, "add", "-A")
    git(root, "commit", "-q", "-m", "Harness: start")
    return root


class TestFinishModes:
    def test_an_executable_file_committed_with_new_content_stays_executable(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        (root / "tool.py").write_text("print(2)\n", encoding="utf-8")
        TicketFinisher([])._commit_paths(root, ["tool.py"], "T9.01: tool", "Body.", {"tool.py": b"print(2)\n"})
        assert git(root, "ls-tree", "HEAD", "--", "tool.py").split()[0] == "100755"
        assert git(root, "show", "HEAD:tool.py") == "print(2)\n"

    def test_a_new_file_committed_with_its_content_gets_the_ordinary_mode(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        TicketFinisher([])._commit_paths(root, ["tool.py"], "T9.01: graph", "Body.", {"graph.svg": b"<svg/>\n"})
        assert git(root, "ls-tree", "HEAD", "--", "graph.svg").split()[0] == "100644"

    def test_a_mode_only_change_of_a_file_the_ticket_does_not_name_is_not_committed(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        os.chmod(root / "tool.py", 0o644)
        (root / "new.py").write_text("x = 1\n", encoding="utf-8")
        TicketFinisher([])._commit_paths(root, ["."], "T6.09: claim", "Body.")
        assert git(root, "ls-tree", "HEAD", "--", "tool.py").split()[0] == "100755"
        assert git(root, "show", "--name-only", "--format=", "HEAD").split() == ["new.py"]

    def test_a_mode_change_of_a_file_the_ticket_names_is_committed(self, tmp_path: Path) -> None:
        root = a_repository(tmp_path)
        os.chmod(root / "tool.py", 0o644)
        TicketFinisher([])._commit_paths(root, ["tool.py"], "T9.01: tool", "Body.")
        assert git(root, "ls-tree", "HEAD", "--", "tool.py").split()[0] == "100644"
