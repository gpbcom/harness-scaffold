"""``ticket_refs.py`` copies the specification links of TICKET.md into PLAN.md and PROGRESS.md, and checks them."""

from __future__ import annotations

# Standard library imports
import subprocess
import sys
from pathlib import Path
from typing import List, Tuple

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.tickets.commands.ticket_refs_command import TicketRefsCommand
from tests.harness.check_ticket.helpers import TICKET_ID, build_root, repo_root, rewrite, ticket_file


class TestTicketRefsCommand:
    SCRIPT = ".claude/scripts/tickets/ticket_refs.py"
    PLAN = f"docs/tickets/{TICKET_ID}/PLAN.md"

    def run(self, root: Path, capsys: pytest.CaptureFixture[str], *args: str) -> Tuple[int, List[str]]:
        code = TicketRefsCommand(root=root).handle([*args, "--ticket", TICKET_ID])
        return code, capsys.readouterr().out.splitlines()

    def with_plan(self, tmp_path: Path) -> Path:
        root = build_root(tmp_path)
        (root / self.PLAN).write_text(
            f"# {TICKET_ID}: Plan\n\n**Plan:** 🟡 Awaiting approval\n\nThe tasks.\n", encoding="utf-8"
        )
        return root

    def test_a_ticket_without_plan_or_progress_passes(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        assert self.run(build_root(tmp_path), capsys, "check") == (0, [])

    def test_a_missing_section_is_named_then_written_by_sync(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        root = self.with_plan(tmp_path)
        assert self.run(root, capsys, "check") == (
            1,
            [f"{self.PLAN}: the 📚 Specifications section is missing. Run sync."],
        )
        assert self.run(root, capsys, "sync") == (0, [])
        text = (root / self.PLAN).read_text(encoding="utf-8")
        assert text.index("**Plan:**") < text.index("<!-- ticket:specs -->") < text.index("The tasks.")
        assert "- [📏 BR-F6-01: Acceptance is proven](../../specs/02-functional/" in text
        assert self.run(root, capsys, "check") == (0, [])

    def test_a_section_out_of_date_is_named(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        root = self.with_plan(tmp_path)
        self.run(root, capsys, "sync")
        rewrite(root, "[📏 BR-F6-01: Acceptance is proven]", "[📏 BR-F6-01: Acceptance, proven]")
        assert self.run(root, capsys, "check") == (
            1,
            [f"{self.PLAN}: the 📚 Specifications section is out of date. Run sync."],
        )

    def test_a_link_to_a_missing_page_is_named(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        root = build_root(tmp_path)
        rewrite(root, "br-f06-01-acceptance-is-proven.md", "br-f06-01-gone.md")
        code, lines = self.run(root, capsys, "check")
        assert code == 1
        assert lines == [
            f"docs/tickets/{TICKET_ID}/TICKET.md: the link "
            "'../../specs/02-functional/f06-customers-and-sales/business-rules/br-f06-01-gone.md' "
            "points to a page that does not exist"
        ]

    def test_a_missing_ticket_is_named(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        root = build_root(tmp_path)
        ticket_file(root).unlink()
        assert self.run(root, capsys, "check") == (1, [f"docs/tickets/{TICKET_ID}/TICKET.md: the file does not exist."])

    def test_the_command_file_refuses_a_bad_ticket(self) -> None:
        result = subprocess.run(
            [sys.executable, str(repo_root() / self.SCRIPT), "check", "--ticket", "T1"],
            capture_output=True,
            text=True,
            check=False,
        )
        assert (result.returncode, result.stdout) == (2, "")
        assert "Invalid ticket: 'T1'. Must look like T1.07." in result.stderr
