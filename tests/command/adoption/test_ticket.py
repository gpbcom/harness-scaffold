from __future__ import annotations

from pathlib import Path
from typing import List

import pytest

from hscaffold.command.adoption.adopt import AdoptCommand
from tests.command.adoption.sample_project import SampleProject


class TestTicketOption:
    @pytest.fixture
    def sample(self) -> SampleProject:
        return SampleProject()

    @pytest.fixture
    def project(self, sample: SampleProject, tmp_path: Path) -> Path:
        """Build a sample that holds the other harness and one ticket that is not planned."""
        folder = sample.python(tmp_path / "project", remote=None)
        (folder / ".claude" / "scripts" / "bootstrap_harness").mkdir(parents=True)
        ticket = folder / "docs" / "tickets" / "T1.01"
        ticket.mkdir(parents=True)
        (ticket / "TICKET.md").write_text("# 🎫 T1.01: A first ticket\n", encoding="utf-8")
        return folder

    def test_the_help_lists_the_tickets_option_with_its_help(self, sample: SampleProject, tmp_path: Path) -> None:
        code, out, _ = sample.run(["adopt", "--help"], tmp_path, tmp_path / "home")
        assert code == 0
        assert "--tickets" in out
        assert AdoptCommand.TICKETS_HELP in " ".join(out.split())

    def test_a_dry_run_of_the_carry_over_exits_zero_and_changes_no_file(
        self, sample: SampleProject, project: Path, tmp_path: Path
    ) -> None:
        before = sample.digest(project)
        code, out, _ = sample.run(["adopt", "--tickets", "--dry-run"], project, tmp_path / "home")
        assert code == 0
        assert "Scanned" not in out
        assert sample.digest(project) == before

    @pytest.mark.parametrize("options", [["--dry-run"], []])
    def test_a_second_run_of_the_carry_over_changes_no_file(
        self, options: List[str], sample: SampleProject, project: Path, tmp_path: Path
    ) -> None:
        first = sample.run(["adopt", "--tickets", *options], project, tmp_path / "home")
        before = sample.digest(project)
        second = sample.run(["adopt", "--tickets", *options], project, tmp_path / "home")
        assert (first[0], second[0]) == (0, 0)
        assert sample.digest(project) == before
