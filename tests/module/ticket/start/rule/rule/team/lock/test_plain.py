from __future__ import annotations

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.ticket.start.rule.rule import StartRule
from hscaffold.module.ticket.start.rule.team.team import StartTeam
from tests.module.ticket.start.rule.rule.helpers import TICKET, a_row, judge, write_plan
from tests.module.ticket.start.rule.rule.team.helpers import TwoClones, a_team_config, a_team_rule, open_pull


class TestStartRuleTeamPlain:
    def test_without_a_tool_only_the_pull_requests_are_read_and_the_note_says_so(self, clones: TwoClones) -> None:
        open_pull(clones, ["src/a.py"])
        write_plan(clones.bob, TICKET, ["src/other.py"])
        rule = a_team_rule(clones.bob, clones, a_team_config(tool="none"))
        verdict = judge(rule, a_row())
        assert verdict.state == StartState.READY
        assert rule.notes == [StartTeam.NOT_VISIBLE_NOTE]
        assert clones.host.calls == ["list_pull_requests"]
        assert clones.tool.calls == []
        assert "@" not in rule.notes[0]

    def test_without_a_tool_an_overlapping_pull_request_still_holds(self, clones: TwoClones) -> None:
        open_pull(clones, ["src/a.py"])
        write_plan(clones.bob, TICKET, ["src/a.py"])
        verdict = judge(a_team_rule(clones.bob, clones, a_team_config(tool="none")), a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [
            StartRule.FILE_REASON.format(file="src/a.py", ticket=StartTeam.PULL_HOLDER.format(number=7))
        ]
        assert clones.tool.calls == []
