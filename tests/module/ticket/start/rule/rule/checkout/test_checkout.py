from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.ticket.start.rule.rule import StartRule
from tests.module.ticket.run.helpers import git
from tests.module.ticket.start.rule.rule.helpers import OTHER, TICKET, a_row, a_rule, judge, merge, write_plan


class TestStartRuleCheckout:
    def test_a_checkout_behind_a_merged_prerequisite_holds_the_ticket(self, root: Path) -> None:
        write_plan(root, OTHER, ["src/b.py"])
        merge(root, TICKET)
        git(root, "update-ref", "refs/remotes/origin/develop", "HEAD")
        git(root, "reset", "-q", "--soft", "HEAD~1")
        verdict = judge(a_rule(root), a_row(OTHER, [TICKET]))
        assert verdict.state is StartState.HELD
        assert verdict.reasons == [StartRule.BEHIND_REASON.format(ticket=TICKET)]
        assert TICKET in verdict.reasons[0]
        assert "hscaffold board prune --rebase-live" in verdict.reasons[0]

    @pytest.mark.parametrize("case", ["held-merge", "no-prerequisite", "finished-unmerged"])
    def test_a_checkout_that_lacks_no_merge_starts_the_ticket(self, root: Path, case: str) -> None:
        write_plan(root, OTHER, ["src/b.py"])
        prerequisites = [] if case == "no-prerequisite" else [TICKET]
        if case == "held-merge":
            merge(root, TICKET)
            git(root, "update-ref", "refs/remotes/origin/develop", "HEAD")
        elif case == "finished-unmerged":
            write_plan(root, TICKET, ["src/own.py"], finished=True)
        rule = a_rule(root)
        assert rule.checkout is not None
        assert judge(rule, a_row(OTHER, prerequisites)).state is StartState.READY
