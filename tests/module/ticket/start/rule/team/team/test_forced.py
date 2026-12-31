from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.module.ticket.start.rule.team.team import StartTeam
from tests.module.ticket.start.rule.team.stand_in_tool import StandInBoardTool
from tests.module.ticket.start.rule.team.team.helpers import (
    ANA,
    BEN,
    LOGGER,
    OTHER,
    THIRD,
    TICKET,
    a_board,
    a_host,
    a_team,
    a_team_config,
    an_item,
)

CLEO = ToolAccount(id="cleo", display_name="Cleo")
REASONS = ["src/b.py is held by T1.03 of Cleo.", "src/a.py is held by T1.02 of Ana."]


def a_forced_comment(person: str, reasons: List[str]) -> str:
    return StartTeam.FORCED_COMMENT.format(ticket=TICKET, person=person, reasons=" ".join(reasons))


class TestStartTeamForced:
    def test_each_ticket_named_in_a_reason_gets_one_comment(self, tmp_path: Path) -> None:
        tool = a_board({}, [an_item(TICKET, BEN), an_item(THIRD, CLEO), an_item(OTHER, ANA)])
        team = a_team(tmp_path, tool, a_host())
        asyncio.run(team.read(TICKET))

        assert asyncio.run(team.forced(TICKET, REASONS)) == [OTHER, THIRD]
        comment = a_forced_comment("Ben", REASONS)
        assert tool.item_comments == {"item-T1.02": [comment], "item-T1.03": [comment]}

    def test_a_ticket_not_named_gets_nothing(self, tmp_path: Path) -> None:
        tool = a_board({}, [an_item(TICKET, BEN), an_item(OTHER, ANA), an_item(THIRD, CLEO)])
        team = a_team(tmp_path, tool, a_host())
        asyncio.run(team.read(TICKET))

        assert asyncio.run(team.forced(TICKET, REASONS[1:])) == [OTHER]
        assert list(tool.item_comments) == ["item-T1.02"]

    def test_the_comment_names_the_person_starting_when_the_ticket_has_no_item(self, tmp_path: Path) -> None:
        tool = a_board({}, [an_item(OTHER, ANA)])
        team = a_team(tmp_path, tool, a_host())
        asyncio.run(team.read(TICKET))

        asyncio.run(team.forced(TICKET, REASONS[1:]))

        assert tool.item_comments["item-T1.02"] == [a_forced_comment(StartTeam.UNKNOWN_PERSON, REASONS[1:])]

    @pytest.mark.parametrize("failure", ["degraded", "unreachable"])
    def test_a_failed_comment_is_skipped_and_warned(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, failure: str
    ) -> None:
        tool = a_board({}, [an_item(TICKET, BEN), an_item(OTHER, ANA)])
        team = a_team(tmp_path, tool, a_host())
        asyncio.run(team.read(TICKET))
        tool.degraded = {"comment"} if failure == "degraded" else set()
        tool.reachable = failure != "unreachable"

        with caplog.at_level(logging.DEBUG, logger=LOGGER):
            commented = asyncio.run(team.forced(TICKET, REASONS))

        assert commented == []
        assert [record for record in caplog.records if record.name == LOGGER and record.levelno == logging.WARNING]

    def test_with_no_tool_nothing_is_commented(self, tmp_path: Path) -> None:
        tool = StandInBoardTool()
        team = a_team(tmp_path, tool, a_host(), a_team_config(ProjectManagementTool.NONE))
        asyncio.run(team.read(TICKET))

        assert asyncio.run(team.forced(TICKET, REASONS)) == []
        assert tool.calls == []
