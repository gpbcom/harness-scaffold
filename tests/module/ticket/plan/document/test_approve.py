from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.module.ticket.plan.document.document import TicketPlanFile
from tests.module.ticket.run.helpers import a_task


def a_written_plan(folder: Path) -> TicketPlanFile:
    plan = TicketPlanFile(folder)
    plan.write("A title", [a_task("K01"), a_task("K02", depends_on=["K01"])])
    return plan


class TestTicketPlanFileApprove:
    def test_a_plan_awaiting_approval_is_approved(self, tmp_path: Path) -> None:
        plan = a_written_plan(tmp_path)
        assert not plan.approved()
        plan.approve()
        assert plan.approved()

    def test_the_first_line_becomes_the_approved_line(self, tmp_path: Path) -> None:
        plan = a_written_plan(tmp_path)
        plan.approve()
        assert plan.path.read_text(encoding="utf-8").splitlines()[0] == TicketPlanFile.APPROVED

    def test_every_other_line_is_unchanged(self, tmp_path: Path) -> None:
        plan = a_written_plan(tmp_path)
        before = plan.path.read_bytes().split(b"\n", 1)
        plan.approve()
        after = plan.path.read_bytes().split(b"\n", 1)
        assert after[0] == TicketPlanFile.APPROVED.encode("utf-8")
        assert after[1] == before[1]

    def test_the_plan_stays_current_and_keeps_its_digest(self, tmp_path: Path) -> None:
        plan = a_written_plan(tmp_path)
        digest = plan.digest()
        assert plan.current()
        plan.approve()
        assert plan.current()
        assert plan.digest() == digest

    def test_approving_an_approved_plan_changes_nothing(self, tmp_path: Path) -> None:
        plan = a_written_plan(tmp_path)
        plan.approve()
        once = plan.path.read_bytes()
        plan.approve()
        assert plan.path.read_bytes() == once
        assert plan.approved()

    def test_voiding_after_approval_gives_back_the_awaiting_text(self, tmp_path: Path) -> None:
        plan = a_written_plan(tmp_path)
        awaiting = plan.path.read_bytes()
        plan.approve()
        plan.void()
        assert not plan.approved()
        assert plan.path.read_bytes() == awaiting
