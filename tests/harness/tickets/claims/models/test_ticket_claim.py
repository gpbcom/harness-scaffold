from __future__ import annotations

# Standard library imports
from dataclasses import FrozenInstanceError
from typing import Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.tickets.claims.models.ticket_claim import TicketClaim


class TestTicketClaim:
    @pytest.mark.parametrize(("account", "expected"), [(None, False), ("", False), ("octocat", True)])
    def test_verified_needs_a_non_empty_login(self, account: Optional[str], expected: bool) -> None:
        assert TicketClaim("T1.01", 5, account, ()).verified is expected

    @pytest.mark.parametrize(
        ("account", "assignees", "expected"),
        [
            ("octocat", ("octocat",), True),
            ("octocat", ("other", "octocat"), True),
            ("octocat", ("other",), False),
            ("octocat", (), False),
            ("octocat", None, False),
            (None, ("octocat",), False),
            ("", ("",), False),
        ],
    )
    def test_mine_is_true_only_when_the_verified_account_is_assigned(
        self, account: Optional[str], assignees: Optional[Tuple[str, ...]], expected: bool
    ) -> None:
        assert TicketClaim("T1.01", 5, account, assignees).mine is expected

    @pytest.mark.parametrize(("assignees", "expected"), [((), True), (None, False), (("octocat",), False)])
    def test_unassigned_is_true_only_for_an_empty_tuple(
        self, assignees: Optional[Tuple[str, ...]], expected: bool
    ) -> None:
        assert TicketClaim("T1.01", 5, "octocat", assignees).unassigned is expected

    def test_others_keeps_the_tracker_order_and_leaves_out_the_account(self) -> None:
        claim = TicketClaim("T1.01", 5, "octocat", ("zed", "octocat", "amy"))
        assert claim.others == ("zed", "amy")

    def test_others_is_empty_when_the_assignees_are_unread(self) -> None:
        assert TicketClaim("T1.01", 5, "octocat", None).others == ()

    @pytest.mark.parametrize(
        ("issue", "assignees", "expected"),
        [(None, ("octocat",), False), (5, ("octocat",), True), (5, ("other",), False), (5, None, False)],
    )
    def test_may_start_needs_an_issue_and_the_account_assigned(
        self, issue: Optional[int], assignees: Optional[Tuple[str, ...]], expected: bool
    ) -> None:
        assert TicketClaim("T1.01", issue, "octocat", assignees).may_start is expected

    @pytest.mark.parametrize("field", ["ticket", "issue", "account", "assignees"])
    def test_the_claim_is_frozen(self, field: str) -> None:
        claim = TicketClaim("T1.01", 5, "octocat", ())
        with pytest.raises(FrozenInstanceError):
            setattr(claim, field, None)
