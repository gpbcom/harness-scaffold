from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
from hscaffold.extension.adapter.pm.trello.reader.reader import TrelloReader
from hscaffold.extension.adapter.pm.trello.trello import TrelloAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolColumnError
from hscaffold.model.extension.adapter.pm.filed.issue.issue import FiledIssue
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from tests.contract.pm.trello.server.server import TrelloStandIn


class TestTrelloAdapterItems:
    @pytest.mark.parametrize(
        ("kind", "roadmap_id"),
        [(BoardItemKind.PHASE, "P4"), (BoardItemKind.EPIC, "E4.2"), (BoardItemKind.TICKET, "T4.13")],
    )
    def test_each_kind_is_one_card_in_the_backlog_titled_with_its_roadmap_id(
        self, new_card: Callable[..., BoardItem], kind: BoardItemKind, roadmap_id: str
    ) -> None:
        item = new_card(roadmap_id=roadmap_id, title="A title", kind=kind)
        assert item.roadmap_id == roadmap_id
        assert item.kind == kind
        assert item.title == f"{roadmap_id} A title"
        assert item.column == TicketState.BACKLOG
        assert item.closed is False

    def test_a_title_that_starts_with_the_roadmap_id_is_kept(self, new_card: Callable[..., BoardItem]) -> None:
        assert new_card(roadmap_id="T4.13", title="T4.13 Already titled").title == "T4.13 Already titled"

    def test_creating_again_returns_the_same_card_with_no_second_post(
        self,
        new_card: Callable[..., BoardItem],
        trello_stand_in: TrelloStandIn,
        card_count: Callable[[TrelloStandIn, str, str], int],
    ) -> None:
        first = new_card()
        second = new_card()
        assert second.tool_id == first.tool_id
        assert card_count(trello_stand_in, "POST", "/1/cards") == 1

    def test_read_item_gives_the_fields_of_the_card(
        self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem]
    ) -> None:
        created = new_card(labels=["phase-4"])
        assert created.tool_id is not None
        read = asyncio.run(trello_adapter.read_item(created.tool_id))
        assert isinstance(read, BoardItem)
        assert read.roadmap_id == "T4.13"
        assert read.kind == BoardItemKind.TICKET
        assert read.column == TicketState.BACKLOG
        assert read.closed is False
        assert read.labels == ["phase-4"]
        assert read.milestone is None
        assert read.url == created.url

    def test_list_items_gives_every_card_that_is_no_issue(
        self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem]
    ) -> None:
        new_card(roadmap_id="P4", kind=BoardItemKind.PHASE)
        new_card(roadmap_id="T4.13")
        asyncio.run(trello_adapter.file_issue("A bug", "Body.", [], "fingerprint-1", FiledIssueKind.BUG))
        items = asyncio.run(trello_adapter.list_items())
        assert sorted(item.roadmap_id for item in items) == ["P4", "T4.13"]
        assert {item.kind for item in items} == {BoardItemKind.PHASE, BoardItemKind.TICKET}

    def test_a_label_added_by_a_person_survives_an_update(
        self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem]
    ) -> None:
        created = new_card(labels=["by-a-person"])
        assert created.tool_id is not None
        updated = asyncio.run(trello_adapter.update_item(created.tool_id, "New title", "New body.", ["phase-4"]))
        assert isinstance(updated, BoardItem)
        assert updated.title == "T4.13 New title"
        assert sorted(updated.labels) == ["by-a-person", "phase-4"]

    def test_an_update_keeps_the_kind_the_links_and_the_members(
        self, trello_adapter: TrelloAdapter, trello_stand_in: TrelloStandIn, new_card: Callable[..., BoardItem]
    ) -> None:
        parent = new_card(roadmap_id="E4.2", kind=BoardItemKind.EPIC)
        child = new_card(roadmap_id="T4.13")
        assert child.tool_id is not None
        assert parent.tool_id is not None
        asyncio.run(trello_adapter.link(LinkKind.PARENT, child.tool_id, parent.tool_id))
        account = asyncio.run(trello_adapter.find_account("accounta"))
        assert account is not None
        asyncio.run(trello_adapter.assign(child.tool_id, account))
        asyncio.run(trello_adapter.update_item(child.tool_id, "Retitled", "Rewritten body.", []))
        read = asyncio.run(trello_adapter.read_item(child.tool_id))
        assert isinstance(read, BoardItem)
        assert read.kind == BoardItemKind.TICKET
        assert read.parent == "E4.2"
        assert read.assignee is not None
        assert read.assignee.id == account.id
        text = str(trello_stand_in.card(child.tool_id)["desc"])
        assert "Rewritten body." in TrelloReader(TrelloApi(), "").body_of(text)

    def test_close_item_closes_the_card_and_keeps_its_list_and_members(
        self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem]
    ) -> None:
        created = new_card()
        assert created.tool_id is not None
        account = asyncio.run(trello_adapter.find_account("accounta"))
        assert account is not None
        asyncio.run(trello_adapter.assign(created.tool_id, account))
        closed = asyncio.run(trello_adapter.close_item(created.tool_id))
        assert isinstance(closed, BoardItem)
        assert closed.closed is True
        assert closed.column == TicketState.BACKLOG
        assert closed.assignee is not None
        assert closed.assignee.id == account.id

    def test_file_issue_gives_one_card_per_fingerprint(
        self,
        trello_adapter: TrelloAdapter,
        trello_stand_in: TrelloStandIn,
        card_count: Callable[[TrelloStandIn, str, str], int],
    ) -> None:
        first = asyncio.run(trello_adapter.file_issue("A bug", "Body.", [], "fingerprint-1", FiledIssueKind.BUG))
        again = asyncio.run(trello_adapter.file_issue("A bug", "Body.", [], "fingerprint-1", FiledIssueKind.BUG))
        other = asyncio.run(
            trello_adapter.file_issue("Another", "Body.", [], "fingerprint-2", FiledIssueKind.USABILITY)
        )
        assert isinstance(first, FiledIssue)
        assert isinstance(again, FiledIssue)
        assert isinstance(other, FiledIssue)
        assert again.tool_id == first.tool_id
        assert first.fingerprint == "fingerprint-1"
        assert first.kind == FiledIssueKind.BUG
        assert other.tool_id != first.tool_id
        assert card_count(trello_stand_in, "POST", "/1/cards") == 2

    def test_ensure_labels_creates_each_label_once(
        self, trello_adapter: TrelloAdapter, trello_stand_in: TrelloStandIn
    ) -> None:
        assert asyncio.run(trello_adapter.ensure_labels(["alpha", "beta"])) is None
        assert asyncio.run(trello_adapter.ensure_labels(["alpha", "beta"])) is None
        created = [call for call in trello_stand_in.calls if call[0] == "POST" and "/labels" in call[1].split("?")[0]]
        assert len(created) == 2

    def test_remove_label_takes_the_label_off_the_card(
        self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem]
    ) -> None:
        created = new_card(labels=["alpha", "beta"])
        assert created.tool_id is not None
        assert asyncio.run(trello_adapter.remove_label(created.tool_id, "alpha")) is None
        read = asyncio.run(trello_adapter.read_item(created.tool_id))
        assert isinstance(read, BoardItem)
        assert read.labels == ["beta"]

    def test_remove_label_does_nothing_for_a_label_the_card_lacks(
        self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem]
    ) -> None:
        created = new_card(labels=["alpha"])
        assert created.tool_id is not None
        assert asyncio.run(trello_adapter.remove_label(created.tool_id, "beta")) is None
        read = asyncio.run(trello_adapter.read_item(created.tool_id))
        assert isinstance(read, BoardItem)
        assert read.labels == ["alpha"]

    @pytest.mark.parametrize("operation", ["ensure_milestone", "close_milestone"])
    def test_milestones_degrade(self, trello_adapter: TrelloAdapter, operation: str) -> None:
        degradation = asyncio.run(getattr(trello_adapter, operation)("Phase 4"))
        assert isinstance(degradation, Degradation)
        assert degradation.adapter == "trello"
        assert degradation.operation == operation
        assert degradation.reason == "Trello has no milestones."
        assert degradation.instead == "The phase is a card of its own, and its tickets carry its label."

    def test_ensure_project_gives_the_board(self, trello_adapter: TrelloAdapter) -> None:
        board = asyncio.run(trello_adapter.ensure_project())
        assert isinstance(board, ProjectBoard)
        assert board.name == TrelloStandIn.BOARD_NAME

    def test_columns_are_the_open_lists_in_board_order(self, trello_adapter: TrelloAdapter) -> None:
        assert asyncio.run(trello_adapter.columns()) == list(TrelloStandIn.LISTS)

    def test_board_url_is_the_url_of_the_ensured_board_with_no_further_call(
        self, trello_adapter: TrelloAdapter, trello_stand_in: TrelloStandIn
    ) -> None:
        board = asyncio.run(trello_adapter.ensure_project())
        assert isinstance(board, ProjectBoard)
        before = list(trello_stand_in.calls)
        assert board.url
        assert trello_adapter.board_url() == board.url
        assert trello_stand_in.calls == before

    def test_a_board_without_its_backlog_list_refuses_to_create_a_card(
        self,
        stand_in_with_lists: Callable[..., TrelloStandIn],
        adapter_on: Callable[[TrelloStandIn], TrelloAdapter],
    ) -> None:
        names = [name for name in TrelloStandIn.LISTS if name != "Backlog"]
        server = stand_in_with_lists(names)
        adapter = adapter_on(server)
        with pytest.raises(SEProjectToolColumnError) as raised:
            asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T4.13", "Title", "Body.", [], None))
        assert "Backlog" in str(raised.value)
        assert server.list_names() == names

    def test_creating_twice_with_a_title_that_starts_with_the_id_and_a_colon_makes_one_card(
        self,
        new_card: Callable[..., BoardItem],
        trello_stand_in: TrelloStandIn,
        card_count: Callable[[TrelloStandIn, str, str], int],
    ) -> None:
        first = new_card(title="T4.13: Trello adapter")
        second = new_card(title="T4.13: Trello adapter")
        assert first.title == "T4.13: Trello adapter"
        assert first.roadmap_id == "T4.13"
        assert second.tool_id == first.tool_id
        assert card_count(trello_stand_in, "POST", "/1/cards") == 1

    def test_an_id_that_is_the_start_of_another_is_not_the_same_card(self, new_card: Callable[..., BoardItem]) -> None:
        longer = new_card(roadmap_id="T4.10", title="T4.10: Jira adapter")
        shorter = new_card(roadmap_id="T4.1", title="T4.10: Jira adapter")
        assert shorter.tool_id != longer.tool_id
        assert shorter.title == "T4.1 T4.10: Jira adapter"
        assert shorter.roadmap_id == "T4.1"

    def test_an_update_keeps_the_id_of_a_title_with_a_colon(
        self, trello_adapter: TrelloAdapter, new_card: Callable[..., BoardItem]
    ) -> None:
        created = new_card(title="T4.13: Trello adapter")
        assert created.tool_id is not None
        updated = asyncio.run(trello_adapter.update_item(created.tool_id, "T4.13: A new title", "A body.", []))
        assert isinstance(updated, BoardItem)
        assert updated.title == "T4.13: A new title"
        assert updated.roadmap_id == "T4.13"

    def test_a_person_card_and_a_blank_card_are_left_out_of_the_listing(
        self, trello_adapter: TrelloAdapter, trello_stand_in: TrelloStandIn, new_card: Callable[..., BoardItem]
    ) -> None:
        new_card(roadmap_id="T4.13")
        for name in ("Fix typo", "   "):
            trello_stand_in.cards[f"card-{len(trello_stand_in.cards) + 1}"] = {
                "id": f"card-{len(trello_stand_in.cards) + 1}",
                "name": name,
                "desc": "",
                "idList": "list-1",
                "closed": False,
                "dueComplete": False,
                "url": "https://trello.com/c/x",
            }
            trello_stand_in.card_members[f"card-{len(trello_stand_in.cards)}"] = []
            trello_stand_in.card_labels[f"card-{len(trello_stand_in.cards)}"] = []
        assert [item.roadmap_id for item in asyncio.run(trello_adapter.list_items())] == ["T4.13"]

    def test_a_ten_thousand_character_body_is_created_and_updated(
        self, trello_adapter: TrelloAdapter, trello_stand_in: TrelloStandIn
    ) -> None:
        body = "A line of the body.\n" * 500
        created = asyncio.run(trello_adapter.create_item(BoardItemKind.TICKET, "T4.13", "Title", body, [], None))
        assert isinstance(created, BoardItem)
        assert created.tool_id is not None
        asyncio.run(trello_adapter.update_item(created.tool_id, "Title", body + "More.", []))
        assert str(trello_stand_in.card(created.tool_id)["desc"]).startswith(body + "More.")
        assert all(len(path) < TrelloStandIn.ADDRESS_CHARS_MAX for _method, path in trello_stand_in.calls)
