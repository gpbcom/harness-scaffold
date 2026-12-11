"""Only a plan's status lines tell its state: a plan about approvals quotes the approval line in its tasks.

T3.18's plan quoted ``**Plan:** 🟢 Approved`` in its briefs while its status line still awaited approval: the start
rule counted it approved, so ``approve`` left it out and ``next`` could have started it unapproved (TKT-3, TKT-20).
"""

from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.tickets.start.ticket_plans import TicketPlans
from tests.harness.tickets.helpers import APPROVED, AWAITING, NEXT, make_repo, write_plan

PUSH_AWAITING = "**Push:** 🟡 Awaiting code review"


class TestPlanStateStatusLine:
    @pytest.mark.parametrize(
        ("status", "body", "expected"),
        [
            (AWAITING, f"- K05 refuses an Edit that adds `{APPROVED}` to a PLAN.md.\n", "planned"),
            (AWAITING, f'```json\n{{"brief": "writes {APPROVED} when the person approves"}}\n```\n', "planned"),
            (AWAITING, f"```text\n{APPROVED}\n```\n", "planned"),
            (APPROVED, "", "approved"),
            (APPROVED, f"- The run writes `{PUSH_AWAITING}` when it stops (TKT-18).\n", "approved"),
            (f"{APPROVED}\n{PUSH_AWAITING}", "", "code_review"),
        ],
    )
    def test_only_the_status_lines_tell_the_state_of_a_plan(
        self, tmp_path: Path, status: str, body: str, expected: str
    ) -> None:
        main = make_repo(tmp_path)
        plan = write_plan(main, NEXT, status)
        plan.write_text(plan.read_text(encoding="utf-8") + body, encoding="utf-8")
        assert TicketPlans().plan_state(main, NEXT) == expected

    def test_a_folder_without_a_plan_has_none(self, tmp_path: Path) -> None:
        assert TicketPlans().plan_state(make_repo(tmp_path), NEXT) == "no_plan"
