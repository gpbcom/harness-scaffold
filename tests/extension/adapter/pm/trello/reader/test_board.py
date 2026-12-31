from __future__ import annotations

# Standard library imports
import asyncio
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
from hscaffold.extension.adapter.pm.trello.reader.reader import TrelloReader
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from hscaffold.model.extension.adapter.pm.tool.column.column import ToolColumn
from hscaffold.model.extension.adapter.pm.tool.label.label import ToolLabel
from tests.contract.pm.trello.server.server import TrelloStandIn


class TestTrelloReaderBoard:
    @staticmethod
    def _count(server: TrelloStandIn, method: str, prefix: str) -> int:
        return len([call for call in server.calls if call[0] == method and call[1].startswith(prefix)])

    def test_find_returns_the_board_named(self, trello_api: TrelloApi) -> None:
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        assert asyncio.run(board.find_board("find")) == ProjectBoard(
            tool_id="board-1",
            name=TrelloStandIn.BOARD_NAME,
            url="https://trello.com/b/board1/harness-roadmap",
        )

    def test_a_new_board_makes_no_call(self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn) -> None:
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        assert board.board_id is None
        assert trello_stand_in.calls == []

    def test_find_caches_the_board(self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn) -> None:
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        first = asyncio.run(board.find_board("find"))
        second = asyncio.run(board.find_board("find"))
        assert first == second
        assert board.board_id == "board-1"
        assert board.url == "https://trello.com/b/board1/harness-roadmap"
        assert self._count(trello_stand_in, "GET", "/1/members/me/boards") == 1

    def test_find_returns_none_for_an_unknown_name(self, trello_api: TrelloApi) -> None:
        board = TrelloReader(trello_api, "Unknown board")
        assert asyncio.run(board.find_board("find")) is None
        assert board.board_id is None

    def test_ensure_creates_a_missing_board_once_without_lists(self, trello_store: CredentialStore) -> None:
        server = TrelloStandIn(board=False)
        server.listen()
        try:
            api = TrelloApi(base_url=server.url, retry_wait_s=0.0, store=trello_store)
            board = TrelloReader(api, "Fresh board")
            first = asyncio.run(board.ensure_board("ensure"))
            second = asyncio.run(board.ensure_board("ensure"))
            posts = [call for call in server.calls if call[0] == "POST" and call[1].startswith("/1/boards")]
            assert first == second
            assert first.name == "Fresh board"
            assert len(posts) == 1
            assert server.forms[-1]["defaultLists"] == "false"
            assert server.list_names() == []
        finally:
            server.close()

    def test_ensure_finds_an_existing_board_without_creating_one(
        self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn
    ) -> None:
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        assert asyncio.run(board.ensure_board("ensure")).tool_id == "board-1"
        assert self._count(trello_stand_in, "POST", "/1/boards") == 0

    def test_require_returns_the_board_id(self, trello_api: TrelloApi) -> None:
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        assert asyncio.run(board.require_board("require")) == "board-1"

    def test_require_refuses_a_missing_board_and_names_it(self, trello_api: TrelloApi) -> None:
        board = TrelloReader(trello_api, "Unknown board")
        with pytest.raises(SEProjectToolRefusedError) as raised:
            asyncio.run(board.require_board("require"))
        assert "Unknown board" in str(raised.value)
        assert raised.value.adapter_id == "trello"

    def test_lists_give_the_open_columns_in_order(self, trello_api: TrelloApi) -> None:
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        assert asyncio.run(board.lists("lists")) == [
            ToolColumn(id=f"list-{number}", name=name) for number, name in enumerate(TrelloStandIn.LISTS, start=1)
        ]

    def test_lists_keep_the_first_of_a_name_and_skip_an_entry_without_an_id_or_a_name(
        self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn
    ) -> None:
        trello_stand_in.lists = [
            {"id": "list-1", "name": "Backlog", "closed": False},
            {"name": "No id", "closed": False},
            {"id": "list-2", "closed": False},
            {"id": "list-3", "name": "Backlog", "closed": False},
            {"id": "list-4", "name": "Done", "closed": False},
        ]
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        assert asyncio.run(board.lists("lists")) == [
            ToolColumn(id="list-1", name="Backlog"),
            ToolColumn(id="list-4", name="Done"),
        ]

    def test_lists_never_creates_a_missing_list(self, trello_store: CredentialStore) -> None:
        server = TrelloStandIn(lists=["Backlog", "Done"])
        server.listen()
        try:
            api = TrelloApi(base_url=server.url, retry_wait_s=0.0, store=trello_store)
            board = TrelloReader(api, TrelloStandIn.BOARD_NAME)
            assert [column.name for column in asyncio.run(board.lists("lists"))] == ["Backlog", "Done"]
            assert server.list_names() == ["Backlog", "Done"]
        finally:
            server.close()

    def test_lists_read_again_on_each_call(self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn) -> None:
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        asyncio.run(board.lists("lists"))
        asyncio.run(board.lists("lists"))
        assert self._count(trello_stand_in, "GET", "/1/boards/board-1/lists") == 2

    def test_a_board_without_labels_gives_none(self, trello_api: TrelloApi) -> None:
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        assert asyncio.run(board.labels("labels")) == []

    def test_labels_give_the_named_labels_only_the_first_of_each_name(
        self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn
    ) -> None:
        trello_stand_in.labels = [
            {"id": "label-1", "name": "bug", "color": "red"},
            {"id": "label-2", "name": "", "color": "blue"},
            {"name": "no id", "color": "blue"},
            {"id": "label-3", "name": "bug", "color": "green"},
            {"id": "label-4", "name": "docs", "color": None},
        ]
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        assert asyncio.run(board.labels("labels")) == [
            ToolLabel(id="label-1", name="bug"),
            ToolLabel(id="label-4", name="docs"),
        ]
        assert asyncio.run(board.label_ids(["docs", "bug"], "labels")) == ["label-4", "label-1"]
        assert self._count(trello_stand_in, "POST", "/1/boards/board-1/labels") == 0

    def test_label_ids_create_each_missing_label_once(
        self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn
    ) -> None:
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        first = asyncio.run(board.label_ids(["bug", "docs"], "labels"))
        assert len(first) == 2
        assert self._count(trello_stand_in, "POST", "/1/boards/board-1/labels") == 2
        second = asyncio.run(board.label_ids(["docs", "bug"], "labels"))
        assert second == [first[1], first[0]]
        assert self._count(trello_stand_in, "POST", "/1/boards/board-1/labels") == 2
        assert {label.name for label in asyncio.run(board.labels("labels"))} == {"bug", "docs"}

    def test_label_ids_of_no_names_makes_no_call(self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn) -> None:
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        names: List[str] = []
        assert asyncio.run(board.label_ids(names, "labels")) == []
        assert trello_stand_in.calls == []

    def test_members_give_tool_accounts(self, trello_api: TrelloApi) -> None:
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        assert asyncio.run(board.members("members")) == [
            ToolAccount(id=member[0], display_name=member[1], handle=member[2]) for member in TrelloStandIn.MEMBERS
        ]

    def test_no_list_is_ever_created(self, trello_api: TrelloApi, trello_stand_in: TrelloStandIn) -> None:
        board = TrelloReader(trello_api, TrelloStandIn.BOARD_NAME)
        asyncio.run(board.ensure_board("ensure"))
        asyncio.run(board.lists("lists"))
        asyncio.run(board.label_ids(["bug"], "labels"))
        asyncio.run(board.members("members"))
        assert self._count(trello_stand_in, "POST", "/1/lists") == 0
