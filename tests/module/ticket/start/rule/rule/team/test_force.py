from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.model.module.ticket.start.verdict.verdict import StartVerdict
from hscaffold.module.ticket.start.rule.assignee.assignee import StartAssignee
from hscaffold.module.ticket.start.rule.rule import StartRule
from hscaffold.module.ticket.start.rule.team.team import StartTeam
from tests.module.ticket.run.helpers import a_limit
from tests.module.ticket.start.rule.rule.helpers import OTHER, TICKET, a_row, judge, write_plan
from tests.module.ticket.start.rule.rule.team.helpers import (
    OTHER_HOLDER,
    OTHER_ITEM,
    OWN_ITEM,
    TwoClones,
    a_team_config,
    a_team_rule,
    publish_of_ana,
)


class TestStartRuleTeamForce:
    @staticmethod
    def held_by_ana(clones: TwoClones) -> StartRule:
        publish_of_ana(clones, ["src/a.py"])
        write_plan(clones.bob, TICKET, ["src/a.py"])
        return a_team_rule(clones.bob, clones)

    def test_a_forced_start_logs_comments_and_publishes(
        self, clones: TwoClones, caplog: pytest.LogCaptureFixture
    ) -> None:
        rule = self.held_by_ana(clones)
        verdict = judge(rule, a_row())
        assert verdict.reasons == [StartRule.FILE_REASON.format(file="src/a.py", ticket=OTHER_HOLDER)]
        caplog.set_level(logging.DEBUG)
        assert asyncio.run(rule.force(a_row(), verdict)) == []
        warnings: List[str] = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
        assert all(any(reason in message for message in warnings) for reason in verdict.reasons)
        assert not any("@" in record.getMessage() for record in caplog.records)
        assert len(clones.tool.item_comments[OTHER_ITEM]) == 2
        assert TICKET in clones.tool.item_comments[OTHER_ITEM][-1]
        assert "@" not in clones.tool.item_comments[OTHER_ITEM][-1]
        [record] = clones.tool.item_comments[OWN_ITEM]
        assert "src/a.py" in record

    def test_a_forced_start_that_cannot_publish_is_still_refused(self, clones: TwoClones) -> None:
        rule = self.held_by_ana(clones)
        verdict = judge(rule, a_row())
        clones.tool.degraded = {"comment"}
        assert asyncio.run(rule.force(a_row(), verdict)) == [StartTeam.UNPUBLISHED_REASON.format(ticket=TICKET)]

    @pytest.mark.parametrize("assignee", [None, StartAssignee([])], ids=["no-assignee", "assignee"])
    def test_without_a_team_the_unforceable_reasons_are_returned(
        self, clones: TwoClones, assignee: Optional[StartAssignee]
    ) -> None:
        rule = StartRule(clones.bob, a_team_config(team=False), limit=a_limit(), assignee=assignee)
        verdict = StartVerdict(
            ticket=TICKET,
            state=StartState.HELD,
            reasons=[StartRule.PREREQUISITE_REASON.format(ticket=OTHER), StartAssignee.REASON.format(ticket=TICKET)],
        )
        assert asyncio.run(rule.force(a_row(), verdict)) == rule.unforceable(verdict)
        assert clones.tool.calls == []
