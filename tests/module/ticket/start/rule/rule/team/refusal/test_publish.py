from __future__ import annotations

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.ticket.start.rule.team.team import StartTeam
from tests.module.ticket.start.rule.rule.helpers import TICKET, a_row, judge, write_plan
from tests.module.ticket.start.rule.rule.team.helpers import OWN_ITEM, TwoClones, a_row_in, a_team_rule


class TestStartRuleTeamPublish:
    def test_an_allowed_start_publishes_the_areas_and_plan_files_on_the_item(self, clones: TwoClones) -> None:
        write_plan(clones.bob, TICKET, ["src/hscaffold/y/b.py"])
        verdict = judge(a_team_rule(clones.bob, clones), a_row_in("src/hscaffold/z/"))
        assert verdict.state == StartState.READY
        [record] = clones.tool.item_comments[OWN_ITEM]
        assert "src/hscaffold/y/b.py" in record
        assert "src/hscaffold/z/" in record
        assert "@" not in record

    def test_a_second_judgement_does_not_publish_again(self, clones: TwoClones) -> None:
        write_plan(clones.bob, TICKET, ["src/a.py"])
        rule = a_team_rule(clones.bob, clones)
        assert judge(rule, a_row()).state == StartState.READY
        assert judge(rule, a_row()).state == StartState.READY
        assert len(clones.tool.item_comments[OWN_ITEM]) == 1

    def test_a_failed_publication_refuses_the_start(self, clones: TwoClones) -> None:
        clones.tool.degraded = {"comment"}
        write_plan(clones.bob, TICKET, ["src/a.py"])
        verdict = judge(a_team_rule(clones.bob, clones), a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartTeam.UNPUBLISHED_REASON.format(ticket=TICKET)]
