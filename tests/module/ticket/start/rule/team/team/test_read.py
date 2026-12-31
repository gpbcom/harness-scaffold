from __future__ import annotations

import asyncio
import inspect
import logging
from pathlib import Path

import pytest

from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import TicketState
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
    a_clone,
    a_host,
    a_pull,
    a_shared_board,
    a_team,
    a_team_config,
    an_item,
)


class TestStartTeamRead:
    @pytest.mark.parametrize("column", [TicketState.RUNNING, TicketState.PLANNED, TicketState.IN_REVIEW])
    def test_another_persons_open_item_with_a_record_holds_its_paths(self, tmp_path: Path, column: TicketState) -> None:
        tool = a_board({OTHER: ["src/b.py", "src/a.py"]}, [an_item(TICKET, BEN), an_item(OTHER, ANA, column=column)])
        team = a_team(tmp_path, tool, a_host())

        assert asyncio.run(team.read(TICKET)) == []
        assert team.holders == [("T1.02 of Ana", ["src/a.py", "src/b.py"])]
        assert team.person == "Ben"

    @pytest.mark.parametrize(
        "item",
        [
            an_item(OTHER, ANA, column=TicketState.DONE),
            an_item(OTHER, ANA, closed=True),
            an_item(OTHER, BEN),
            an_item(OTHER, None),
        ],
        ids=["done", "closed", "held-by-the-person-starting", "unassigned"],
    )
    def test_an_item_that_is_not_another_persons_open_one_is_ignored(self, tmp_path: Path, item: BoardItem) -> None:
        tool = a_board({OTHER: ["src/a.py"]}, [an_item(TICKET, BEN), item])
        team = a_team(tmp_path, tool, a_host())

        assert asyncio.run(team.read(TICKET)) == []
        assert team.holders == []
        assert team.owners == {}

    def test_every_assigned_item_counts_when_the_ticket_has_no_item(self, tmp_path: Path) -> None:
        tool = a_board({OTHER: ["src/a.py"]}, [an_item(OTHER, ANA)])
        team = a_team(tmp_path, tool, a_host())

        asyncio.run(team.read(TICKET))

        assert team.holders == [("T1.02 of Ana", ["src/a.py"])]
        assert team.person is None

    def test_owners_name_the_person_of_each_other_ticket(self, tmp_path: Path) -> None:
        cleo = ToolAccount(id="cleo", display_name="Cleo")
        tool = a_board(
            {OTHER: ["src/a.py"]},
            [an_item(TICKET, BEN), an_item(OTHER, ANA), an_item(THIRD, cleo, tool_id=None)],
        )
        team = a_team(tmp_path, tool, a_host())

        asyncio.run(team.read(TICKET))

        assert team.owners == {OTHER: "Ana", THIRD: "Cleo"}
        assert team.owner(OTHER) == "Ana"
        assert team.owner("T9.99") is None
        assert team.holders == [("T1.02 of Ana", ["src/a.py"])]

    def test_an_item_with_no_record_holds_nothing(self, tmp_path: Path) -> None:
        tool = a_board({}, [an_item(TICKET, BEN), an_item(OTHER, ANA)])
        tool.item_comments = {"item-T1.02": ["An ordinary comment."]}
        team = a_team(tmp_path, tool, a_host())

        assert asyncio.run(team.read(TICKET)) == []
        assert team.holders == []

    def test_an_open_pull_request_holds_its_changed_files(self, tmp_path: Path) -> None:
        clone = a_clone(tmp_path, {"feature/T2.01": ["src/b.py", "src/x/y.py"]})
        team = a_team(clone, a_shared_board(), a_host(a_pull(7, "feature/T2.01")))

        assert asyncio.run(team.read(TICKET)) == []
        assert team.holders == [
            ("T1.02 of Ana", ["src/a.py"]),
            ("open pull request #7", ["src/b.py", "src/x/y.py"]),
        ]

    def test_the_pull_requests_of_the_ticket_and_of_the_person_starting_are_left_out(self, tmp_path: Path) -> None:
        clone = a_clone(tmp_path, {"feature/T1.01": ["src/a.py"], "feature/T1.03": ["src/b.py"]})
        tool = a_board({}, [an_item(TICKET, BEN), an_item(THIRD, BEN)])
        team = a_team(clone, tool, a_host(a_pull(7, "feature/T1.01"), a_pull(8, "feature/T1.03")))

        assert asyncio.run(team.read(TICKET)) == []
        assert team.holders == []

    def test_a_second_read_starts_again(self, tmp_path: Path) -> None:
        tool = a_shared_board()
        team = a_team(tmp_path, tool, a_host())
        asyncio.run(team.read(TICKET))

        asyncio.run(team.read(TICKET))
        assert team.holders == [("T1.02 of Ana", ["src/a.py"])]

        tool.items = []
        asyncio.run(team.read(TICKET))
        assert (team.holders, team.owners, team.notes, team.person) == ([], {}, [], None)

    def test_an_unreachable_tool_refuses_the_start_at_once(self, tmp_path: Path) -> None:
        tool = a_shared_board()
        tool.reachable = False
        host = a_host()
        team = a_team(tmp_path, tool, host)

        reasons = asyncio.run(team.read(TICKET))

        assert reasons == [StartTeam.UNREACHABLE_REASON.format(place=StartTeam.TOOL_PLACE)]
        assert host.calls == []

    def test_an_unreachable_host_refuses_the_start(self, tmp_path: Path) -> None:
        host = a_host()
        host.reachable = False
        team = a_team(tmp_path, a_shared_board(), host)

        reasons = asyncio.run(team.read(TICKET))

        assert reasons == [StartTeam.UNREACHABLE_REASON.format(place=StartTeam.HOST_PLACE)]

    def test_an_unreadable_record_refuses_the_start(self, tmp_path: Path) -> None:
        tool = a_shared_board()
        tool.degraded = {"comments"}
        team = a_team(tmp_path, tool, a_host())

        reasons = asyncio.run(team.read(TICKET))

        assert reasons == [StartTeam.UNREAD_RECORD_REASON.format(ticket=OTHER)]
        assert team.holders == []

    def test_the_reasons_of_the_tool_come_before_those_of_the_host(self, tmp_path: Path) -> None:
        tool = a_shared_board()
        tool.degraded = {"comments"}
        host = a_host()
        host.reachable = False
        team = a_team(tmp_path, tool, host)

        assert asyncio.run(team.read(TICKET)) == [
            StartTeam.UNREAD_RECORD_REASON.format(ticket=OTHER),
            StartTeam.UNREACHABLE_REASON.format(place=StartTeam.HOST_PLACE),
        ]

    def test_unreadable_changed_files_refuse_the_start(self, tmp_path: Path) -> None:
        clone = a_clone(tmp_path, {})
        team = a_team(clone, a_board({}, [an_item(TICKET, BEN)]), a_host(a_pull(7, "feature/T2.01")))

        reasons = asyncio.run(team.read(TICKET))

        assert reasons == [StartTeam.UNREAD_PULL_REASON.format(number=7)]
        assert team.holders == []

    def test_with_no_tool_only_the_pull_requests_are_read_and_a_note_says_so(self, tmp_path: Path) -> None:
        clone = a_clone(tmp_path, {"feature/T2.01": ["src/b.py"]})
        host = a_host(a_pull(7, "feature/T2.01"))
        team = a_team(clone, None, host, a_team_config(ProjectManagementTool.NONE))

        assert asyncio.run(team.read(TICKET)) == []
        assert team.tool is None
        assert host.calls == ["list_pull_requests"]
        assert team.holders == [("open pull request #7", ["src/b.py"])]
        assert team.notes == [StartTeam.NOT_VISIBLE_NOTE]

    def test_with_no_tool_a_given_tool_is_never_called(self, tmp_path: Path) -> None:
        tool = StandInBoardTool()
        team = a_team(tmp_path, tool, a_host(), a_team_config(ProjectManagementTool.NONE))

        asyncio.run(team.read(TICKET))

        assert tool.calls == []

    def test_a_degraded_list_of_pull_requests_reads_nothing_and_refuses_nothing(self, tmp_path: Path) -> None:
        host = a_host(a_pull(7, "feature/T2.01"))
        host.degradation = Degradation(operation="list_pull_requests", reason="No pull requests.", instead="Nothing.")
        team = a_team(tmp_path, a_shared_board(), host)

        assert asyncio.run(team.read(TICKET)) == []
        assert team.holders == [("T1.02 of Ana", ["src/a.py"])]

    def test_no_reason_note_or_log_holds_an_email_or_a_token(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        ana = ToolAccount(id="ana@example.com", display_name="Ana", handle="ana@example.com")
        ben = ToolAccount(id="ben@example.com", display_name="Ben", handle="ben@example.com")
        tool = a_board({}, [an_item(TICKET, ben), an_item(OTHER, ana)])
        tool.degraded = {"comments"}
        address = "https://secret-token-value@example.test/pr"
        clone = a_clone(tmp_path, {})
        team = a_team(clone, tool, a_host(a_pull(7, "feature/T2.01", address)))

        with caplog.at_level(logging.DEBUG, logger=LOGGER):
            reasons = asyncio.run(team.read(TICKET))

        logs = [record.getMessage() for record in caplog.records if record.name.startswith("hscaffold.module")]
        said = " ".join([*reasons, *team.notes, *team.owners.values(), *logs])
        assert len(reasons) == 2
        assert "@" not in said
        assert "secret-token-value" not in said

    def test_no_project_tool_call_is_sent_to_a_thread(self) -> None:
        module = inspect.getmodule(StartTeam)

        assert module is not None
        assert "to_thread" not in inspect.getsource(module)
