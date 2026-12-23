from __future__ import annotations

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.ticket.start.rule.rule import StartRule
from hscaffold.module.ticket.start.rule.team.team import StartTeam
from tests.module.ticket.start.rule.rule.helpers import OTHER, THIRD, TICKET, a_row, judge, write_plan
from tests.module.ticket.start.rule.rule.team.helpers import ANA, TwoClones, a_team_rule


class TestStartRuleTeamPrerequisite:
    def test_an_unmerged_prerequisite_of_another_person_names_that_person(self, clones: TwoClones) -> None:
        write_plan(clones.bob, TICKET, ["src/a.py"])
        verdict = judge(a_team_rule(clones.bob, clones), a_row(prerequisites=[OTHER]))
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartTeam.PREREQUISITE_REASON.format(ticket=OTHER, person=ANA)]
        assert "@" not in verdict.reasons[0]

    def test_a_prerequisite_nobody_else_holds_names_no_person(self, clones: TwoClones) -> None:
        write_plan(clones.bob, TICKET, ["src/a.py"])
        verdict = judge(a_team_rule(clones.bob, clones), a_row(prerequisites=[THIRD]))
        assert verdict.reasons == [StartRule.PREREQUISITE_REASON.format(ticket=THIRD)]
