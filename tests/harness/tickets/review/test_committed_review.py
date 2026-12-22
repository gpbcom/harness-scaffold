"""A ticket committed on ``feature/tickets`` is in review, an icon before its ID or not, and never starts (TKT-23).

T9.05's commit read ``🎫 T9.05: Install scripts``: ``tickets.py watch`` reported it ``✅ approved · ▶️ may start`` and
printed ``CAN START T9.05`` for a ticket already pushed to the shared pull request #463 (L-155).
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from bootstrap_harness.tickets.group.group_report import GroupReport
from tests.harness.tickets.helpers import (
    APPROVED,
    NEXT,
    OTHER_AREA,
    PHASE,
    SAME_AREA,
    git,
    lines,
    make_repo,
    run,
    write_plan,
)

SHARED_BRANCH = "feature/tickets"


def committed_with_an_icon(tmp_path: Path) -> Path:
    """Return a checkout whose ``feature/tickets`` holds NEXT's commit, its subject after an icon, its plan approved."""
    main = make_repo(tmp_path)
    for ticket in (NEXT, OTHER_AREA):
        write_plan(main, ticket, APPROVED)
    git(main, "checkout", "-B", SHARED_BRANCH)
    git(main, "commit", "--allow-empty", "-m", f"🎫 {NEXT}: Install scripts")
    return main


class TestCommittedReview:
    def test_resolve_shows_a_ticket_committed_with_an_icon_in_review(self, tmp_path: Path) -> None:
        result = run(committed_with_an_icon(tmp_path), "resolve", "--json", PHASE)
        assert result.returncode == 0, result.stderr
        states = {row["ticket"]: row for row in json.loads(result.stdout)}
        assert states[NEXT]["state"] == "review"
        assert not states[NEXT]["can_start"]

    def test_next_never_starts_a_ticket_committed_with_an_icon(self, tmp_path: Path) -> None:
        assert NEXT not in lines(run(committed_with_an_icon(tmp_path), "next", PHASE))

    def test_check_refuses_a_ticket_committed_with_an_icon_even_forced(self, tmp_path: Path) -> None:
        result = run(committed_with_an_icon(tmp_path), "check", "--ticket", NEXT, "--force")
        assert result.returncode == 1
        assert "already finished" in result.stdout

    @pytest.mark.parametrize(
        ("title", "ticket", "expected"),
        [
            (f"Tickets {SAME_AREA}, {NEXT}", NEXT, True),
            (f"{NEXT}: Install scripts", NEXT, True),
            (f"Tickets {SAME_AREA}, {OTHER_AREA}", NEXT, False),
            (f"{SAME_AREA}: Something else", NEXT, False),
        ],
    )
    def test_the_shared_pull_request_is_shown_for_every_ticket_its_title_names(
        self, title: str, ticket: str, expected: bool
    ) -> None:
        listing = json.dumps([{"number": 463, "headRefOid": "abc", "title": title, "headRefName": SHARED_BRANCH}])
        found = GroupReport().own_pull_request(listing, ticket)
        assert (found == ("463", "abc")) == expected
