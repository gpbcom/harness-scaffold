from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import ClassVar, List, Optional

import pytest

COMMAND = Path(__file__).resolve().parents[4] / ".claude" / "scripts" / "layout" / "rewrite_ticket_documents.py"


class TestRewriteTicketDocumentsCommand:
    MOVES: ClassVar[str] = "moves:\n  old.module.name: new.module.name\n"
    OLD: ClassVar[str] = "backend/services/devops/x.py and old.module.name\n"
    NEW: ClassVar[str] = "backend/devops/x.py and new.module.name\n"

    @pytest.fixture
    def a_root(self, tmp_path: Path) -> Path:
        (tmp_path / "moves.yaml").write_text(self.MOVES, encoding="utf-8")
        for ticket in ("T1.20", "T1.21"):
            folder = tmp_path / "docs/tickets" / ticket
            folder.mkdir(parents=True)
            (folder / "TICKET.md").write_text(self.OLD, encoding="utf-8")
        return tmp_path

    def run_command(self, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(COMMAND), "--root", str(root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    def read(self, root: Path, ticket: str) -> str:
        return (root / "docs/tickets" / ticket / "TICKET.md").read_text(encoding="utf-8")

    def test_the_given_tickets_are_rewritten_and_each_file_is_printed(self, a_root: Path) -> None:
        result = self.run_command(a_root, "--moves", str(a_root / "moves.yaml"), "--ticket", "T1.20")
        assert result.returncode == 0, result.stderr
        assert "docs/tickets/T1.20/TICKET.md" in result.stdout
        assert self.read(a_root, "T1.20") == self.NEW
        assert self.read(a_root, "T1.21") == self.OLD

    def test_several_tickets_can_be_given(self, a_root: Path) -> None:
        result = self.run_command(
            a_root, "--moves", str(a_root / "moves.yaml"), "--ticket", "T1.20", "--ticket", "T1.21"
        )
        assert result.returncode == 0, result.stderr
        assert self.read(a_root, "T1.21") == self.NEW

    def test_check_rewrites_nothing_and_returns_one_when_a_file_would_change(self, a_root: Path) -> None:
        result = self.run_command(a_root, "--moves", str(a_root / "moves.yaml"), "--ticket", "T1.20", "--check")
        assert result.returncode == 1
        assert "docs/tickets/T1.20/TICKET.md" in result.stdout
        assert self.read(a_root, "T1.20") == self.OLD

    def test_check_returns_zero_when_no_file_would_change(self, a_root: Path) -> None:
        self.run_command(a_root, "--moves", str(a_root / "moves.yaml"), "--ticket", "T1.20")
        result = self.run_command(a_root, "--moves", str(a_root / "moves.yaml"), "--ticket", "T1.20", "--check")
        assert result.returncode == 0, result.stderr
        assert "TICKET.md" not in result.stdout

    @pytest.mark.parametrize("content", ["moves: [unclosed\n", "- just\n- a list\n", "moves: 3\n", None])
    def test_an_unreadable_or_malformed_moves_file_returns_two_with_a_message(
        self, a_root: Path, content: Optional[str]
    ) -> None:
        moves = a_root / "bad.yaml"
        if content is not None:
            moves.write_text(content, encoding="utf-8")
        result = self.run_command(a_root, "--moves", str(moves), "--ticket", "T1.20")
        assert result.returncode == 2
        assert result.stderr.strip()
        assert self.read(a_root, "T1.20") == self.OLD

    @pytest.mark.parametrize("args", [[], ["--unknown"], ["--ticket"]])
    def test_a_usage_error_returns_two(self, a_root: Path, args: List[str]) -> None:
        result = self.run_command(a_root, "--moves", str(a_root / "moves.yaml"), *args)
        assert result.returncode == 2
        assert result.stderr.strip()
