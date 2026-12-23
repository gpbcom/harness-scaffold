from __future__ import annotations

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.pm.enums import TicketState
from hscaffold.model.module.ticket.start.enums import StartPlace, StartState
from hscaffold.module.ticket.start.rule.rule import StartRule
from hscaffold.module.ticket.start.rule.team.team import StartTeam
from tests.module.ticket.run.helpers import a_limit
from tests.module.ticket.start.rule.rule.helpers import OTHER, TICKET, a_row, judge, write_plan
from tests.module.ticket.start.rule.rule.team.helpers import (
    ANA,
    OTHER_HOLDER,
    OTHER_ITEM,
    TwoClones,
    a_row_in,
    a_team_config,
    a_team_rule,
    an_item,
    merge_on_remote,
    publish_of_ana,
    publish_paths_of_ana,
)


class TestStartRuleTeamTicket:
    def test_a_file_under_an_area_of_another_persons_running_ticket_is_held(self, clones: TwoClones) -> None:
        publish_of_ana(clones, ["docs/ana.md"], area="src/hscaffold/x/")
        write_plan(clones.bob, TICKET, ["src/hscaffold/x/module.py"])
        verdict = judge(a_team_rule(clones.bob, clones), a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartRule.FILE_REASON.format(file="src/hscaffold/x/module.py", ticket=OTHER_HOLDER)]
        assert not any("@" in reason for reason in verdict.reasons)

    def test_an_area_of_the_row_is_compared_with_the_files_of_another_persons_ticket(self, clones: TwoClones) -> None:
        publish_of_ana(clones, ["src/hscaffold/x/module.py"])
        write_plan(clones.bob, TICKET, ["docs/bob.md"])
        verdict = judge(a_team_rule(clones.bob, clones), a_row_in("src/hscaffold/x/"))
        assert verdict.reasons == [StartRule.FILE_REASON.format(file="src/hscaffold/x/", ticket=OTHER_HOLDER)]

    def test_another_folder_with_done_prerequisites_is_ready(self, clones: TwoClones) -> None:
        publish_of_ana(clones, ["src/hscaffold/x/module.py"])
        merge_on_remote(clones.bob, "T1.00")
        write_plan(clones.bob, TICKET, ["src/hscaffold/y/module.py"])
        rule = a_team_rule(clones.bob, clones)
        verdict = judge(rule, a_row(prerequisites=["T1.00"]))
        assert verdict.state == StartState.READY
        assert verdict.place == StartPlace.CHECKOUT
        assert verdict.reasons == []
        assert rule.notes == []

    def test_a_ticket_in_review_still_refuses(self, clones: TwoClones) -> None:
        publish_of_ana(clones, ["src/hscaffold/x/module.py"])
        clones.tool.items[1] = an_item(OTHER, OTHER_ITEM, ANA, TicketState.IN_REVIEW)
        write_plan(clones.bob, TICKET, ["src/hscaffold/x/module.py"])
        verdict = judge(a_team_rule(clones.bob, clones), a_row())
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [StartRule.FILE_REASON.format(file="src/hscaffold/x/module.py", ticket=OTHER_HOLDER)]

    def test_a_done_item_does_not_refuse(self, clones: TwoClones) -> None:
        publish_of_ana(clones, ["src/hscaffold/x/module.py"])
        clones.tool.items[1] = an_item(OTHER, OTHER_ITEM, ANA, TicketState.DONE)
        write_plan(clones.bob, TICKET, ["src/hscaffold/x/module.py"])
        assert judge(a_team_rule(clones.bob, clones), a_row()).state == StartState.READY

    @pytest.mark.parametrize("separator", ["/", "\\"], ids=["posix", "windows"])
    def test_the_verdict_does_not_depend_on_the_path_separator(self, clones: TwoClones, separator: str) -> None:
        publish_paths_of_ana(clones, [separator.join(["src", "hscaffold", "x", ""])])
        write_plan(clones.bob, TICKET, ["src/hscaffold/x/module.py"])
        row = a_row_in(separator.join(["src", "hscaffold", "x", ""]))
        verdict = judge(a_team_rule(clones.bob, clones), row)
        assert verdict.state == StartState.HELD
        assert verdict.reasons == [
            StartRule.FILE_REASON.format(file=path, ticket=OTHER_HOLDER)
            for path in ("src/hscaffold/x/", "src/hscaffold/x/module.py")
        ]

    def test_a_configuration_without_a_team_section_has_no_team_condition(self, clones: TwoClones) -> None:
        publish_of_ana(clones, ["src/hscaffold/x/module.py"])
        write_plan(clones.bob, TICKET, ["src/hscaffold/x/module.py"])
        rule = StartRule(clones.bob, a_team_config(team=False), limit=a_limit())
        assert rule.team is None
        verdict = judge(rule, a_row())
        assert verdict.state == StartState.READY
        assert verdict.reasons == []
        assert rule.notes == []

    def test_a_configuration_with_a_team_section_builds_the_team_without_calling_out(self, clones: TwoClones) -> None:
        rule = StartRule(clones.bob, a_team_config())
        assert isinstance(rule.team, StartTeam)
        assert rule.team.holders == []
        assert rule.notes == []
        assert clones.tool.calls == []
        assert clones.host.calls == []
