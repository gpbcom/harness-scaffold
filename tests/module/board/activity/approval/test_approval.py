from __future__ import annotations

# Standard library imports
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.team.config import TeamConfig
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.board.activity.approval.approval import ActivityApprovalLine
from hscaffold.model.module.board.claim.enums import ClaimReleaseReason, ClaimVerification
from hscaffold.model.module.board.claim.record.record import ClaimRecord
from hscaffold.model.module.board.claim.register.register import ClaimRegister
from hscaffold.model.module.board.view.ticket.ticket import BoardTicketLine
from hscaffold.model.module.ticket.approval.enums import ApprovalKind
from hscaffold.module.board.activity.approval.approval import WaitingApprovals
from hscaffold.module.ticket.plan.document.document import TicketPlanFile


class TestWaitingApprovals:
    @staticmethod
    def team() -> TeamConfig:
        people = [
            ("rob", ["reviewer"], True),
            ("ada", ["lead"], True),
            ("ina", ["lead", "reviewer"], False),
            ("dan", ["developer"], True),
            ("zoe", ["lead", "reviewer"], True),
        ]
        return TeamConfig.model_validate(
            {
                "people": [
                    {"id": name, "name": name.title(), "git-account": name, "roles": roles, "active": active}
                    for name, roles, active in people
                ],
                "roles": [{"name": "lead"}, {"name": "reviewer"}, {"name": "developer"}],
                "approvers": {"plan": ["lead"], "push": ["reviewer", "lead"], "release": ["lead"]},
            }
        )

    @staticmethod
    def write_plan(root: Path, ticket: str, approved: bool, push: Optional[str] = None) -> Path:
        plan = TicketPlanFile(root / "docs" / "tickets" / ticket)
        pushes = {"awaiting": plan.push_awaiting_line(), "approved": plan.push_approved_line()}
        lines = [plan.approved_line() if approved else plan.awaiting_line()]
        if push:
            lines.append(pushes[push])
        plan.path.parent.mkdir(parents=True)
        plan.path.write_text("\n".join([*lines, "", f"# Plan of {ticket}", ""]), encoding="utf-8")
        return plan.path

    @staticmethod
    def ticket(roadmap_id: str, state: TicketState = TicketState.IN_REVIEW) -> BoardTicketLine:
        return BoardTicketLine(roadmap_id=roadmap_id, title=f"Ticket {roadmap_id}", state=state)

    @staticmethod
    def claim(ticket: str, person: str, release_reason: Optional[ClaimReleaseReason] = None) -> ClaimRecord:
        moment = datetime(2026, 1, 5, 9, 0, tzinfo=UTC)
        return ClaimRecord(
            ticket=ticket,
            person=person,
            verified=ClaimVerification.STATED,
            claimed_at=moment,
            last_activity_at=moment,
            release_reason=release_reason,
        )

    @staticmethod
    def line(kind: ApprovalKind, ticket: str, author: Optional[str] = None) -> ActivityApprovalLine:
        roles, people = (
            (["lead"], ["ada", "zoe"]) if kind == ApprovalKind.PLAN else (["reviewer", "lead"], ["rob", "ada", "zoe"])
        )
        return ActivityApprovalLine(kind=kind, ticket=ticket, author=author, roles=roles, people=people)

    @staticmethod
    def contents(root: Path) -> Dict[str, Optional[bytes]]:
        return {str(path.relative_to(root)): path.read_bytes() if path.is_file() else None for path in root.rglob("*")}

    @pytest.mark.parametrize(
        ("kind", "roles", "people"),
        [
            (ApprovalKind.PLAN, ["lead"], ["ada", "zoe"]),
            (ApprovalKind.PUSH, ["reviewer", "lead"], ["rob", "ada", "zoe"]),
            (ApprovalKind.RELEASE, ["lead"], ["ada", "zoe"]),
        ],
    )
    def test_who_gives_the_roles_in_order_and_the_active_holders_in_team_order(
        self, tmp_path: Path, kind: ApprovalKind, roles: List[str], people: List[str]
    ) -> None:
        assert WaitingApprovals(tmp_path, self.team()).who(kind) == (roles, people)

    def test_a_plan_that_is_not_approved_waits_for_its_approval(self, tmp_path: Path) -> None:
        self.write_plan(tmp_path, "T6.12", approved=False)

        lines = WaitingApprovals(tmp_path, self.team()).lines([self.ticket("T6.12")], ClaimRegister())

        assert lines == [self.line(ApprovalKind.PLAN, "T6.12")]

    def test_an_unapproved_plan_waits_only_for_the_plan_even_with_a_push_awaiting(self, tmp_path: Path) -> None:
        self.write_plan(tmp_path, "T6.12", approved=False, push="awaiting")

        lines = WaitingApprovals(tmp_path, self.team()).lines([self.ticket("T6.12")], ClaimRegister())

        assert lines == [self.line(ApprovalKind.PLAN, "T6.12")]

    def test_an_approved_plan_with_a_push_awaiting_code_review_waits_for_the_push(self, tmp_path: Path) -> None:
        self.write_plan(tmp_path, "T6.12", approved=True, push="awaiting")

        lines = WaitingApprovals(tmp_path, self.team()).lines([self.ticket("T6.12")], ClaimRegister())

        assert lines == [self.line(ApprovalKind.PUSH, "T6.12")]

    @pytest.mark.parametrize("push", ["approved", None])
    def test_an_approved_plan_with_no_push_awaiting_waits_for_nothing(
        self, tmp_path: Path, push: Optional[str]
    ) -> None:
        self.write_plan(tmp_path, "T6.12", approved=True, push=push)

        assert WaitingApprovals(tmp_path, self.team()).lines([self.ticket("T6.12")], ClaimRegister()) == []

    def test_a_ticket_without_a_plan_waits_for_nothing(self, tmp_path: Path) -> None:
        assert WaitingApprovals(tmp_path, self.team()).lines([self.ticket("T6.12")], ClaimRegister()) == []

    @pytest.mark.parametrize(("approved", "push"), [(False, None), (True, "awaiting")])
    def test_a_done_ticket_waits_for_nothing(self, tmp_path: Path, approved: bool, push: Optional[str]) -> None:
        self.write_plan(tmp_path, "T6.12", approved=approved, push=push)
        tickets = [self.ticket("T6.12", TicketState.DONE)]

        assert WaitingApprovals(tmp_path, self.team()).lines(tickets, ClaimRegister()) == []

    def test_the_author_is_the_person_of_the_live_claim_of_the_ticket(self, tmp_path: Path) -> None:
        self.write_plan(tmp_path, "T6.12", approved=False)
        claims = ClaimRegister(claims=[self.claim("T6.13", "rob"), self.claim("T6.12", "dan")])

        lines = WaitingApprovals(tmp_path, self.team()).lines([self.ticket("T6.12")], claims)

        assert lines == [self.line(ApprovalKind.PLAN, "T6.12", author="dan")]

    @pytest.mark.parametrize("release_reason", list(ClaimReleaseReason))
    def test_a_released_claim_gives_no_author(self, tmp_path: Path, release_reason: ClaimReleaseReason) -> None:
        self.write_plan(tmp_path, "T6.12", approved=False)
        claims = ClaimRegister(claims=[self.claim("T6.12", "dan", release_reason)])

        lines = WaitingApprovals(tmp_path, self.team()).lines([self.ticket("T6.12")], claims)

        assert lines == [self.line(ApprovalKind.PLAN, "T6.12")]

    def test_the_lines_come_in_the_order_of_the_tickets_given(self, tmp_path: Path) -> None:
        self.write_plan(tmp_path, "T6.12", approved=False)
        self.write_plan(tmp_path, "T6.13", approved=True, push="awaiting")
        self.write_plan(tmp_path, "T5.19", approved=False)
        tickets = [self.ticket(ticket) for ticket in ["T6.13", "T5.19", "T6.12"]]

        lines = WaitingApprovals(tmp_path, self.team()).lines(tickets, ClaimRegister())

        assert [(line.ticket, line.kind) for line in lines] == [
            ("T6.13", ApprovalKind.PUSH),
            ("T5.19", ApprovalKind.PLAN),
            ("T6.12", ApprovalKind.PLAN),
        ]

    def test_a_plan_that_cannot_be_read_is_left_out_with_a_warning(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        self.write_plan(tmp_path, "T6.12", approved=False).write_bytes(b"\xff\xfe")
        self.write_plan(tmp_path, "T6.13", approved=False)
        tickets = [self.ticket("T6.12"), self.ticket("T6.13")]

        lines = WaitingApprovals(tmp_path, self.team()).lines(tickets, ClaimRegister())

        assert lines == [self.line(ApprovalKind.PLAN, "T6.13")]
        assert any(
            record.levelno == logging.WARNING and record.name == WaitingApprovals.__module__
            for record in caplog.records
        )

    def test_listing_changes_nothing_under_the_root(self, tmp_path: Path) -> None:
        self.write_plan(tmp_path, "T6.12", approved=False)
        self.write_plan(tmp_path, "T6.13", approved=True, push="awaiting")
        before = self.contents(tmp_path)
        tickets = [self.ticket(ticket) for ticket in ["T6.12", "T6.13", "T5.19"]]

        WaitingApprovals(tmp_path, self.team()).lines(tickets, ClaimRegister(claims=[self.claim("T6.12", "dan")]))

        assert self.contents(tmp_path) == before
