from __future__ import annotations

# Standard library imports
from pathlib import Path

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.start.rule.rule.helpers import OTHER, THIRD, TICKET, a_row, a_rule, judge, merge, write_plan


class TestStartRulePrerequisite:
    def test_a_prerequisite_not_done_holds_the_ticket_and_is_named(self, root: Path) -> None:
        verdict = judge(a_rule(root), a_row(prerequisites=[THIRD, OTHER]))
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [
            StartRule.PREREQUISITE_REASON.format(ticket=OTHER),
            StartRule.PREREQUISITE_REASON.format(ticket=THIRD),
        ]

    def test_a_merged_prerequisite_lets_the_ticket_start(self, root: Path) -> None:
        merge(root, OTHER)
        verdict = judge(a_rule(root), a_row(prerequisites=[OTHER]))
        assert verdict.state == StartState.READY
        assert verdict.reasons == []

    def test_a_finished_prerequisite_lets_the_ticket_start(self, root: Path) -> None:
        write_plan(root, OTHER, ["src/other.py"], finished=True)
        verdict = judge(a_rule(root), a_row(prerequisites=[OTHER]))
        assert verdict.state == StartState.READY

    def test_a_finished_but_unmerged_prerequisite_sharing_a_mergeable_file_holds_the_ticket(
        self, python_root: Path
    ) -> None:
        write_plan(python_root, OTHER, ["pyproject.toml"], finished=True)
        verdict = judge(a_rule(python_root, ["python"]), a_row(prerequisites=[OTHER]))
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartRule.UNMERGED_REASON.format(ticket=OTHER, file="pyproject.toml")]

    def test_a_ticket_of_the_previous_sprint_that_is_no_prerequisite_never_holds(self, root: Path) -> None:
        write_plan(root, THIRD, ["src/third.py"], approved=False)
        verdict = judge(a_rule(root), a_row(TICKET, prerequisites=[], sprint="S02"), group=[TICKET, THIRD])
        assert verdict.state == StartState.READY
