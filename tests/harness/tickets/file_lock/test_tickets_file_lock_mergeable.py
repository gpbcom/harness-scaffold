"""Two tickets may both change a mergeable file: the second one starts, in its own worktree (TKT-16).

The project-management adapters (T4.09 to T4.15) each add one entry point to ``pyproject.toml``: the file lock ran them
one after the other, though nothing else links them.
"""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from tests.harness.tickets.file_lock.helpers import (
    DOCS,
    HELM,
    PACKS,
    TICKETS,
    make_file_lock_repo,
    write_plan_with_files,
)
from tests.harness.tickets.helpers import APPROVED, SHARED_BRANCH, git, lines, open_ticket, run

MANIFEST = "pyproject.toml"


class TestTicketsFileLockMergeable:
    @pytest.mark.parametrize(
        "shared",
        [MANIFEST, "uv.lock", "mkdocs.yml", "tests/contract/README.md", "tests/contract/.graphify/graph.svg"],
    )
    def test_a_ticket_that_shares_only_a_mergeable_file_may_start(self, tmp_path: Path, shared: str) -> None:
        main = make_file_lock_repo(tmp_path)
        write_plan_with_files(main, HELM, APPROVED, [shared])
        open_ticket(main, HELM)
        write_plan_with_files(main, PACKS, APPROVED, [shared])
        result = run(main, "check", "--ticket", PACKS)
        assert result.returncode == 0, result.stdout

    def test_next_starts_every_ticket_that_shares_only_mergeable_files(self, tmp_path: Path) -> None:
        main = make_file_lock_repo(tmp_path)
        for ticket in (HELM, PACKS, DOCS):
            write_plan_with_files(main, ticket, APPROVED, [MANIFEST])
        assert lines(run(main, "next", HELM, PACKS, DOCS)) == [HELM, PACKS, DOCS]

    def test_any_other_shared_file_still_holds_the_ticket_and_is_the_only_one_named(self, tmp_path: Path) -> None:
        main = make_file_lock_repo(tmp_path)
        write_plan_with_files(main, HELM, APPROVED, [MANIFEST, "docs/technical/ci.md"])
        open_ticket(main, HELM)
        write_plan_with_files(main, PACKS, APPROVED, [MANIFEST, "docs/technical/ci.md"])
        result = run(main, "check", "--ticket", PACKS)
        assert lines(result) == [
            f"{HELM} is open in {main} and changes docs/technical/ci.md too: wait for it (file lock)."
        ]

    def test_a_ticket_whose_prerequisite_is_not_merged_still_waits(self, tmp_path: Path) -> None:
        main = make_file_lock_repo(tmp_path)
        tickets = {**TICKETS, PACKS: {**TICKETS[PACKS], "deps": [DOCS]}}
        (tmp_path / "graph.json").write_text(json.dumps({"tickets": tickets}), encoding="utf-8")
        write_plan_with_files(main, DOCS, APPROVED, ["infra/terraform/main.tf"])
        git(main, "checkout", "-q", "-b", SHARED_BRANCH)
        git(main, "add", "-A")
        git(main, "commit", "-q", "-m", f"{DOCS}: finished, pull request open")
        write_plan_with_files(main, HELM, APPROVED, [MANIFEST])
        open_ticket(main, HELM)
        write_plan_with_files(main, PACKS, APPROVED, [MANIFEST])
        result = run(main, "check", "--ticket", PACKS)
        assert result.returncode == 1
        assert f"changes {MANIFEST}" in result.stdout
