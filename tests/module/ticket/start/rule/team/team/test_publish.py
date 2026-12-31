from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.module.ticket.start.rule.team.team import StartTeam
from tests.module.ticket.start.rule.team.stand_in_tool import StandInBoardTool
from tests.module.ticket.start.rule.team.team.helpers import (
    BEN,
    LOGGER,
    TICKET,
    a_board,
    a_host,
    a_record,
    a_team,
    a_team_config,
    an_item,
)

PATHS = ["src/a.py", "src/b.py"]
UNPUBLISHED = StartTeam.UNPUBLISHED_REASON.format(ticket=TICKET)


class TestStartTeamPublish:
    def test_the_record_is_commented_once_on_the_tickets_item(self, tmp_path: Path) -> None:
        tool = a_board({}, [an_item(TICKET, BEN)])
        team = a_team(tmp_path, tool, a_host())
        asyncio.run(team.read(TICKET))

        assert asyncio.run(team.publish(TICKET, PATHS)) is None
        assert tool.item_comments == {"item-T1.01": [a_record(TICKET, PATHS)]}

    def test_publishing_the_same_paths_twice_comments_once(self, tmp_path: Path) -> None:
        tool = a_board({}, [an_item(TICKET, BEN)])
        team = a_team(tmp_path, tool, a_host())
        asyncio.run(team.read(TICKET))
        asyncio.run(team.publish(TICKET, PATHS))

        assert asyncio.run(team.publish(TICKET, list(reversed(PATHS)))) is None
        assert len(tool.item_comments["item-T1.01"]) == 1

    def test_publishing_other_paths_comments_again(self, tmp_path: Path) -> None:
        tool = a_board({TICKET: ["src/a.py"]}, [an_item(TICKET, BEN)])
        team = a_team(tmp_path, tool, a_host())
        asyncio.run(team.read(TICKET))

        assert asyncio.run(team.publish(TICKET, PATHS)) is None
        assert tool.item_comments["item-T1.01"][-1] == a_record(TICKET, PATHS)

    def test_a_record_that_cannot_be_read_is_written_again(self, tmp_path: Path) -> None:
        tool = a_board({TICKET: PATHS}, [an_item(TICKET, BEN)])
        team = a_team(tmp_path, tool, a_host())
        asyncio.run(team.read(TICKET))
        tool.degraded = {"comments"}

        assert asyncio.run(team.publish(TICKET, PATHS)) is None
        assert len(tool.item_comments["item-T1.01"]) == 2

    @pytest.mark.parametrize("items", [[], [an_item(TICKET, BEN, tool_id=None)]], ids=["no-item", "no-tool-id"])
    def test_a_ticket_with_no_item_to_write_on_is_not_published(self, tmp_path: Path, items: List[BoardItem]) -> None:
        tool = a_board({}, items)
        team = a_team(tmp_path, tool, a_host())
        asyncio.run(team.read(TICKET))

        assert asyncio.run(team.publish(TICKET, PATHS)) == UNPUBLISHED
        assert tool.item_comments == {}

    @pytest.mark.parametrize("failure", ["degraded", "unreachable"])
    def test_a_comment_that_fails_is_not_published_and_is_warned(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture, failure: str
    ) -> None:
        tool = a_board({}, [an_item(TICKET, BEN)])
        team = a_team(tmp_path, tool, a_host())
        asyncio.run(team.read(TICKET))
        tool.degraded = {"comment"} if failure == "degraded" else set()
        tool.reachable = failure != "unreachable"

        with caplog.at_level(logging.DEBUG, logger=LOGGER):
            reason = asyncio.run(team.publish(TICKET, PATHS))

        assert reason == UNPUBLISHED
        assert [record for record in caplog.records if record.name == LOGGER and record.levelno == logging.WARNING]
        assert tool.item_comments == {}

    def test_with_no_tool_nothing_is_published(self, tmp_path: Path) -> None:
        tool = StandInBoardTool()
        team = a_team(tmp_path, tool, a_host(), a_team_config(ProjectManagementTool.NONE))
        asyncio.run(team.read(TICKET))

        assert asyncio.run(team.publish(TICKET, PATHS)) is None
        assert tool.calls == []
        assert tool.item_comments == {}
