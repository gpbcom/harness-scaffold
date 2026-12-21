from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartPlace, StartState
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.start.rule.rule.helpers import (
    TICKET,
    a_repository,
    a_row,
    a_rule,
    begin_journal,
    judge,
    merge,
    start_journal,
    write_plan,
)


class TestStartRuleState:
    def test_a_merged_ticket_is_done(self, root: Path) -> None:
        merge(root, TICKET)
        verdict = judge(a_rule(root), a_row())
        assert verdict.state == StartState.DONE
        assert verdict.ticket == TICKET

    def test_a_finished_ticket_is_done(self, root: Path) -> None:
        write_plan(root, TICKET, ["src/own.py"], finished=True)
        assert judge(a_rule(root), a_row()).state == StartState.DONE

    def test_a_complete_journal_gives_review(self, root: Path) -> None:
        begin_journal(root, TICKET, integrated=True)
        assert judge(a_rule(root), a_row()).state == StartState.REVIEW

    def test_a_ticket_without_a_plan_is_held(self, tmp_path: Path) -> None:
        a_repository(tmp_path)
        verdict = judge(a_rule(tmp_path), a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartRule.PLAN_REASON.format(ticket=TICKET)]

    def test_a_plan_not_approved_is_held_with_no_other_reason(self, tmp_path: Path) -> None:
        a_repository(tmp_path)
        write_plan(tmp_path, TICKET, ["src/own.py"], approved=False)
        verdict = judge(a_rule(tmp_path), a_row(prerequisites=["T1.02"]))
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartRule.PLAN_REASON.format(ticket=TICKET)]

    def test_a_started_journal_not_running_in_this_process_is_held(self, root: Path) -> None:
        start_journal(root, TICKET)
        verdict = judge(a_rule(root), a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartRule.STARTED_REASON.format(ticket=TICKET)]

    def test_a_started_journal_of_a_ticket_running_in_this_process_is_ready(self, root: Path) -> None:
        start_journal(root, TICKET)
        verdict = judge(a_rule(root), a_row(), running={TICKET})
        assert verdict.state == StartState.READY
        assert verdict.place == StartPlace.CHECKOUT

    def test_the_machine_over_its_limits_holds_the_ticket(self, root: Path) -> None:
        verdict = judge(a_rule(root, over=True), a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartRule.LIMIT_REASON]

    def test_a_ticket_with_nothing_against_it_is_ready_in_the_checkout(self, root: Path) -> None:
        verdict = judge(a_rule(root), a_row())
        assert verdict.state == StartState.READY
        assert verdict.place == StartPlace.CHECKOUT
