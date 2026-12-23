from __future__ import annotations

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartPlace, StartState
from hscaffold.module.ticket.start.rule.rule import StartRule
from hscaffold.module.ticket.start.rule.team.team import StartTeam
from tests.module.ticket.start.rule.rule.helpers import TICKET, a_row, judge, write_plan
from tests.module.ticket.start.rule.rule.team.helpers import (
    OTHER_ITEM,
    TwoClones,
    a_team_config,
    a_team_rule,
    open_pull,
)


class TestStartRuleTeamPull:
    def test_a_file_an_open_pull_request_changes_is_held_by_its_number(self, clones: TwoClones) -> None:
        open_pull(clones, ["src/a.py"])
        write_plan(clones.bob, TICKET, ["src/a.py"])
        verdict = judge(a_team_rule(clones.bob, clones), a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [
            StartRule.FILE_REASON.format(file="src/a.py", ticket=StartTeam.PULL_HOLDER.format(number=7))
        ]
        assert "open pull request #7" in verdict.reasons[0]
        assert "@" not in verdict.reasons[0]
        assert OTHER_ITEM not in clones.tool.item_comments

    def test_a_pull_request_sharing_only_a_mergeable_file_does_not_hold(self, clones: TwoClones) -> None:
        open_pull(clones, ["pyproject.toml"])
        write_plan(clones.bob, TICKET, ["pyproject.toml"])
        rule = a_team_rule(clones.bob, clones, a_team_config(languages=["python"]))
        verdict = judge(rule, a_row())
        assert verdict.state == StartState.READY
        assert verdict.place == StartPlace.CHECKOUT
        assert verdict.reasons == []
