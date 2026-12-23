from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartPlace, StartState
from hscaffold.module.ticket.start.rule.assignee.assignee import StartAssignee
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.run.helpers import a_config, a_limit
from tests.module.ticket.start.rule.rule.helpers import (
    OTHER,
    TICKET,
    a_row,
    a_rule,
    begin_journal,
    judge,
    merge,
    write_plan,
)


class TestStartRuleAssignee:
    def test_a_ready_ticket_of_nobody_verified_is_held_with_the_assignee_reason(self, root: Path) -> None:
        rule = StartRule(root, a_config(), limit=a_limit(), assignee=StartAssignee([]))
        verdict = judge(rule, a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons[-1] == StartAssignee.REASON.format(ticket=TICKET)
        assert len(verdict.reasons) == 1

    def test_a_ready_ticket_of_the_person_starting_it_is_ready_in_the_checkout(self, root: Path) -> None:
        before = judge(a_rule(root), a_row())
        rule = StartRule(root, a_config(), limit=a_limit(), assignee=StartAssignee([TICKET]))
        verdict = judge(rule, a_row())
        assert verdict == before
        assert verdict.state == StartState.READY
        assert verdict.place == StartPlace.CHECKOUT

    def test_a_ready_ticket_of_the_person_starting_it_keeps_its_worktree(self, python_root: Path) -> None:
        write_plan(python_root, OTHER, ["pyproject.toml"])
        before = judge(a_rule(python_root, ["python"]), a_row())
        rule = StartRule(python_root, a_config(["python"]), limit=a_limit(), assignee=StartAssignee([TICKET]))
        verdict = judge(rule, a_row())
        assert verdict == before
        assert verdict.state == StartState.READY
        assert verdict.place == StartPlace.WORKTREE

    def test_a_ticket_in_a_worktree_of_nobody_verified_is_held(self, python_root: Path) -> None:
        write_plan(python_root, OTHER, ["pyproject.toml"])
        rule = StartRule(python_root, a_config(["python"]), limit=a_limit(), assignee=StartAssignee([]))
        verdict = judge(rule, a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartAssignee.REASON.format(ticket=TICKET)]

    def test_the_assignee_reason_comes_after_the_reason_of_a_prerequisite(self, root: Path) -> None:
        rule = StartRule(root, a_config(), limit=a_limit(), assignee=StartAssignee([]))
        verdict = judge(rule, a_row(prerequisites=[OTHER]))
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [
            StartRule.PREREQUISITE_REASON.format(ticket=OTHER),
            StartAssignee.REASON.format(ticket=TICKET),
        ]

    def test_the_assignee_reason_comes_after_the_reason_of_a_plan_not_approved(self, root: Path) -> None:
        write_plan(root, TICKET, ["src/own.py"], approved=False)
        rule = StartRule(root, a_config(), limit=a_limit(), assignee=StartAssignee([]))
        verdict = judge(rule, a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [
            StartRule.PLAN_REASON.format(ticket=TICKET),
            StartAssignee.REASON.format(ticket=TICKET),
        ]

    @pytest.mark.parametrize("given", [False, True], ids=["no-assignee", "inactive-assignee"])
    @pytest.mark.parametrize(
        ("arrange", "prerequisites", "state", "reasons"),
        [
            pytest.param(lambda root: None, [], StartState.READY, [], id="ready"),
            pytest.param(
                lambda root: None,
                [OTHER],
                StartState.HELD,
                [StartRule.PREREQUISITE_REASON.format(ticket=OTHER)],
                id="held",
            ),
            pytest.param(lambda root: merge(root, TICKET), [], StartState.DONE, [], id="done"),
            pytest.param(
                lambda root: begin_journal(root, TICKET, integrated=True), [], StartState.REVIEW, [], id="review"
            ),
        ],
    )
    def test_without_an_active_assignee_the_verdict_is_unchanged(
        self,
        root: Path,
        given: bool,
        arrange: Callable[[Path], None],
        prerequisites: List[str],
        state: StartState,
        reasons: List[str],
    ) -> None:
        arrange(root)
        assignee: Optional[StartAssignee] = StartAssignee([], active=False) if given else None
        rule = StartRule(root, a_config(), limit=a_limit(), assignee=assignee)
        verdict = judge(rule, a_row(prerequisites=prerequisites))
        assert verdict.state == state
        assert verdict.reasons == reasons
        assert verdict.place == StartPlace.CHECKOUT

    @pytest.mark.parametrize(
        ("arrange", "state"),
        [
            pytest.param(lambda root: merge(root, TICKET), StartState.DONE, id="done"),
            pytest.param(lambda root: begin_journal(root, TICKET, integrated=True), StartState.REVIEW, id="review"),
        ],
    )
    def test_a_done_or_reviewed_ticket_of_nobody_verified_gets_no_assignee_reason(
        self, root: Path, arrange: Callable[[Path], None], state: StartState
    ) -> None:
        arrange(root)
        rule = StartRule(root, a_config(), limit=a_limit(), assignee=StartAssignee([]))
        verdict = judge(rule, a_row())
        assert verdict.state == state
        assert verdict.reasons == []
