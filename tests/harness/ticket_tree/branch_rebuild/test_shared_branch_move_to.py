"""``SharedBranch.move_to`` moves the main checkout to a commit and keeps the running tickets' work (TKT-5, TKT-16)."""

from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.tickets.tree.models.exceptions import SETicketTreeError
from bootstrap_harness.tickets.tree.work.shared_branch import SharedBranch
from tests.harness.ticket_tree.branch_rebuild.helpers import (
    OWN_FILE,
    TARGET_ONLY,
    commit_own,
    develop_moves,
    fetch,
    main_with_remote,
    snapshot,
)
from tests.harness.ticket_tree.helpers import TICKET, git, state_path

TRACKED = {TARGET_ONLY: "one\n"}


def at_work(tmp_path: Path) -> Path:
    """Return a main checkout whose ticket changed ``a.txt`` and holds one commit that develop lacks."""
    main = main_with_remote(tmp_path, TRACKED)
    commit_own(main, {OWN_FILE: "own\n"})
    (main / "a.txt").write_text("A\nb\nc\n", encoding="utf-8")
    return main


class TestSharedBranchMoveTo:
    def test_moving_to_the_commit_head_is_at_changes_nothing(self, tmp_path: Path) -> None:
        main = at_work(tmp_path)
        before = snapshot(main)
        result = SharedBranch().move_to(main, git(main, "rev-parse", "HEAD"))
        assert result == {"moved": False, "head": before[0]}
        assert snapshot(main) == before

    def test_a_target_that_is_not_a_descendant_of_head_keeps_the_tickets_work(self, tmp_path: Path) -> None:
        main = at_work(tmp_path)
        develop_moves(tmp_path, {TARGET_ONLY: "two\n", "a.txt": "a\nb\nC\n"})
        target = fetch(main)
        result = SharedBranch().move_to(main, target)
        assert result["moved"] is True
        assert result["head"] == target
        assert git(main, "rev-parse", "HEAD") == target
        assert (main / TARGET_ONLY).read_text(encoding="utf-8") == "two\n"
        assert (main / "a.txt").read_text(encoding="utf-8") == "A\nb\nC\n"
        assert not (main / OWN_FILE).exists()

    def test_the_open_tickets_state_base_becomes_the_target(self, tmp_path: Path) -> None:
        main = at_work(tmp_path)
        develop_moves(tmp_path, {TARGET_ONLY: "two\n"})
        target = fetch(main)
        SharedBranch().move_to(main, target)
        state = json.loads(state_path(main, TICKET).read_text(encoding="utf-8"))
        assert state["base"] == target

    def test_a_conflicting_uncommitted_file_is_refused_and_nothing_changes(self, tmp_path: Path) -> None:
        main = at_work(tmp_path)
        develop_moves(tmp_path, {TARGET_ONLY: "two\n", "a.txt": "X\nb\nc\n"})
        target = fetch(main)
        before = snapshot(main)
        state_before = state_path(main, TICKET).read_text(encoding="utf-8")
        with pytest.raises(SETicketTreeError) as refusal:
            SharedBranch().move_to(main, target)
        assert "a.txt" in str(refusal.value)
        assert str(refusal.value).endswith("Nothing was changed.")
        assert snapshot(main) == before
        assert state_path(main, TICKET).read_text(encoding="utf-8") == state_before
        assert (main / TARGET_ONLY).read_text(encoding="utf-8") == "one\n"
