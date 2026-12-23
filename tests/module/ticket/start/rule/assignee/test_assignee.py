from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.ticket.start.rule.assignee.assignee import StartAssignee
from hscaffold.module.ticket.start.rule.rule import StartRule


class TestStartAssignee:
    def test_a_ticket_of_the_person_starting_is_not_held(self) -> None:
        assert StartAssignee(["T1.01", "T1.02"]).reason("T1.02") is None

    @pytest.mark.parametrize("own", [[], ["T1.01"]])
    def test_a_ticket_not_of_the_person_starting_is_held_by_name(self, own: List[str]) -> None:
        assert StartAssignee(own).reason("T2.04") == StartAssignee.REASON.format(ticket="T2.04")

    @pytest.mark.parametrize("ticket_id", ["T1.01", "T2.04"])
    def test_an_inactive_condition_holds_no_ticket(self, ticket_id: str) -> None:
        assert StartAssignee(["T1.01"], active=False).reason(ticket_id) is None

    def test_the_tickets_are_kept_as_a_list_in_the_order_given(self) -> None:
        assert StartAssignee(("T2.04", "T1.01")).own == ["T2.04", "T1.01"]

    @pytest.mark.parametrize("ticket_id", ["T1.01", "T12.34"])
    def test_its_own_reason_of_any_ticket_is_recognised(self, ticket_id: str) -> None:
        assert StartAssignee([]).is_reason(StartAssignee.REASON.format(ticket=ticket_id))

    @pytest.mark.parametrize(
        "reason",
        [
            StartRule.PLAN_REASON.format(ticket="T1.01"),
            StartRule.STARTED_REASON.format(ticket="T1.01"),
            StartRule.PREREQUISITE_REASON.format(ticket="T1.01"),
            StartRule.UNMERGED_REASON.format(ticket="T1.01", file="pyproject.toml"),
            StartRule.FILE_REASON.format(file="src/a.py", ticket="T1.01"),
            StartRule.LIMIT_REASON,
        ],
    )
    def test_another_reason_of_the_start_rule_is_not_recognised(self, reason: str) -> None:
        assert not StartAssignee([]).is_reason(reason)
