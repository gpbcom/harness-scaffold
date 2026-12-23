from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.ticket.start.rule.assignee.assignee import StartAssignee
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.run.helpers import a_config, a_limit
from tests.module.ticket.start.rule.rule.helpers import OTHER, TICKET, a_row, judge


class TestStartRuleForce:
    def test_only_the_assignee_reason_of_a_held_ticket_is_never_skipped(self, root: Path) -> None:
        rule = StartRule(root, a_config(), limit=a_limit(), assignee=StartAssignee([]))
        verdict = judge(rule, a_row(prerequisites=[OTHER]))
        assert len(verdict.reasons) == 2
        assert rule.unforceable(verdict) == [StartAssignee.REASON.format(ticket=TICKET)]

    @pytest.mark.parametrize(
        "reasons",
        [[], [StartRule.PREREQUISITE_REASON.format(ticket=OTHER), StartRule.LIMIT_REASON]],
        ids=["ready", "held-by-other-reasons"],
    )
    def test_a_verdict_without_the_assignee_reason_is_wholly_forceable(self, root: Path, reasons: List[str]) -> None:
        rule = StartRule(root, a_config(), limit=a_limit(), assignee=StartAssignee([]))
        state = StartState.HELD if reasons else StartState.READY
        verdict = StartVerdict(ticket=TICKET, state=state, reasons=reasons)
        assert rule.unforceable(verdict) == []

    def test_a_rule_without_an_assignee_has_no_unforceable_reason(self, root: Path) -> None:
        rule = StartRule(root, a_config(), limit=a_limit())
        verdict = StartVerdict(
            ticket=TICKET, state=StartState.HELD, reasons=[StartAssignee.REASON.format(ticket=TICKET)]
        )
        assert rule.unforceable(verdict) == []
