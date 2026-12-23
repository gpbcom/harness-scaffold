from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.ticket.start.enums import StartState
from hscaffold.module.ticket.start.rule.team.team import StartTeam
from tests.module.ticket.start.rule.rule.helpers import TICKET, a_row, judge, write_plan
from tests.module.ticket.start.rule.rule.team.helpers import TwoClones, a_team_rule


class TestStartRuleTeamUnreachable:
    @pytest.mark.parametrize(
        ("adapter", "place"),
        [("tool", StartTeam.TOOL_PLACE), ("host", StartTeam.HOST_PLACE)],
        ids=["tool", "host"],
    )
    def test_an_unreachable_adapter_refuses_the_start(self, clones: TwoClones, adapter: str, place: str) -> None:
        getattr(clones, adapter).reachable = False
        write_plan(clones.bob, TICKET, ["src/a.py"])
        verdict = judge(a_team_rule(clones.bob, clones), a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartTeam.UNREACHABLE_REASON.format(place=place)]
        assert clones.tool.item_comments == {}
