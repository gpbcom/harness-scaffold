from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.notion.notion import NotionAdapter
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolColumnError
from hscaffold.model.extension.adapter.pm.item.link.link import ItemLink
from hscaffold.model.extension.adapter.pm.project.board.board import ProjectBoard
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.notion.server.server import NotionStandIn


class TestNotionBoard:
    @staticmethod
    def _create(adapter: NotionAdapter, kind: BoardItemKind, roadmap_id: str) -> BoardItem:
        item = asyncio.run(adapter.create_item(kind, roadmap_id, "A title", "A body", [], None))
        assert isinstance(item, BoardItem)
        assert item.tool_id is not None
        return item

    @staticmethod
    def _read(adapter: NotionAdapter, tool_id: Optional[str]) -> BoardItem:
        assert tool_id is not None
        item = asyncio.run(adapter.read_item(tool_id))
        assert isinstance(item, BoardItem)
        return item

    @staticmethod
    def _patches(stand_in: NotionStandIn) -> List[str]:
        return [path for method, path in stand_in.calls if method == "PATCH"]

    @pytest.mark.parametrize(
        ("kind", "roadmap_id"),
        [(BoardItemKind.PHASE, "P4"), (BoardItemKind.EPIC, "E4.3"), (BoardItemKind.TICKET, "T4.14")],
    )
    def test_an_item_is_created_once_with_its_id_and_kind_and_never_twice(
        self, stand_in: NotionStandIn, notion_adapter: NotionAdapter, kind: BoardItemKind, roadmap_id: str
    ) -> None:
        first = self._create(notion_adapter, kind, roadmap_id)
        second = self._create(notion_adapter, kind, roadmap_id)

        assert first.tool_id == second.tool_id
        assert first.roadmap_id == roadmap_id
        assert first.kind == kind
        assert first.title.startswith(roadmap_id)
        assert stand_in.calls.count(("POST", "/v1/pages")) == 1
        assert [item.roadmap_id for item in asyncio.run(notion_adapter.list_items())] == [roadmap_id]

    def test_a_phase_is_read_back_from_its_id_on_a_database_without_kind(
        self, notion_adapter_without_relation: NotionAdapter
    ) -> None:
        created = self._create(notion_adapter_without_relation, BoardItemKind.PHASE, "P4")

        item = self._read(notion_adapter_without_relation, created.tool_id)

        assert item.kind == BoardItemKind.PHASE
        assert item.roadmap_id == "P4"

    def test_the_parent_and_blocked_by_links_fill_the_relations_read_back_as_roadmap_ids(
        self, notion_adapter: NotionAdapter
    ) -> None:
        epic = self._create(notion_adapter, BoardItemKind.EPIC, "E4.3")
        blocker = self._create(notion_adapter, BoardItemKind.TICKET, "T4.13")
        ticket = self._create(notion_adapter, BoardItemKind.TICKET, "T4.14")
        assert epic.tool_id
        assert blocker.tool_id
        assert ticket.tool_id

        parent = asyncio.run(notion_adapter.link(LinkKind.PARENT, ticket.tool_id, epic.tool_id))
        blocked = asyncio.run(notion_adapter.link(LinkKind.BLOCKED_BY, ticket.tool_id, blocker.tool_id))

        assert parent == ItemLink(
            kind=LinkKind.PARENT, from_id=ticket.tool_id, to_id=epic.tool_id, tool_link="Parent", exact=True
        )
        assert isinstance(blocked, ItemLink)
        assert blocked.tool_link == "Blocked by"
        item = self._read(notion_adapter, ticket.tool_id)
        assert item.parent == "E4.3"
        assert item.blocked_by == ["T4.13"]

    def test_a_link_without_relation_properties_degrades_and_writes_nothing(
        self, stand_in_without_relation: NotionStandIn, notion_adapter_without_relation: NotionAdapter
    ) -> None:
        first = self._create(notion_adapter_without_relation, BoardItemKind.TICKET, "T4.13")
        second = self._create(notion_adapter_without_relation, BoardItemKind.TICKET, "T4.14")
        assert first.tool_id
        assert second.tool_id

        answer = asyncio.run(notion_adapter_without_relation.link(LinkKind.PARENT, second.tool_id, first.tool_id))

        assert isinstance(answer, Degradation)
        assert answer.adapter == "notion"
        assert answer.operation == "link"
        assert self._patches(stand_in_without_relation) == []

    def test_the_relation_properties_are_added_once_and_a_second_call_writes_nothing(
        self, stand_in_without_relation: NotionStandIn, notion_adapter_without_relation: NotionAdapter
    ) -> None:
        first = self._create(notion_adapter_without_relation, BoardItemKind.TICKET, "T4.13")
        second = self._create(notion_adapter_without_relation, BoardItemKind.TICKET, "T4.14")
        assert first.tool_id
        assert second.tool_id

        added = asyncio.run(notion_adapter_without_relation.add_relation_properties())
        link = asyncio.run(notion_adapter_without_relation.link(LinkKind.PARENT, second.tool_id, first.tool_id))
        patches = len(self._patches(stand_in_without_relation))
        again = asyncio.run(notion_adapter_without_relation.add_relation_properties())

        assert added == ["Parent", "Blocked by"]
        assert isinstance(link, ItemLink)
        assert again == []
        assert len(self._patches(stand_in_without_relation)) == patches

    @pytest.mark.parametrize("state", list(TicketState))
    def test_a_move_sets_the_status_to_the_mapped_value(
        self, notion_adapter: NotionAdapter, state: TicketState
    ) -> None:
        created = self._create(notion_adapter, BoardItemKind.TICKET, "T4.14")
        assert created.tool_id

        asyncio.run(notion_adapter.move_item(created.tool_id, state))

        assert self._read(notion_adapter, created.tool_id).column == state

    def test_a_missing_status_is_reported_by_check_columns_with_a_warning(
        self, notion_adapter_without_relation: NotionAdapter, caplog: pytest.LogCaptureFixture
    ) -> None:
        assert notion_adapter_without_relation.mapping is not None

        with caplog.at_level(logging.WARNING):
            missing = asyncio.run(
                notion_adapter_without_relation.check_columns(notion_adapter_without_relation.mapping)
            )

        assert missing == [TicketState.IN_REVIEW]
        warnings = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
        assert any("In review" in message or "in-review" in message for message in warnings)

    def test_a_move_to_a_missing_status_is_refused_and_writes_nothing(
        self, stand_in_without_relation: NotionStandIn, notion_adapter_without_relation: NotionAdapter
    ) -> None:
        created = self._create(notion_adapter_without_relation, BoardItemKind.TICKET, "T4.14")
        assert created.tool_id

        with pytest.raises(SEProjectToolColumnError):
            asyncio.run(notion_adapter_without_relation.move_item(created.tool_id, TicketState.IN_REVIEW))

        assert self._patches(stand_in_without_relation) == []

    @pytest.mark.parametrize("handle", ["Carol", "carol@example.com", "carol"])
    def test_an_account_is_found_by_name_email_or_local_part_across_the_pages_of_users(
        self, notion_adapter: NotionAdapter, handle: str
    ) -> None:
        account = asyncio.run(notion_adapter.find_account(handle))

        assert account == ToolAccount(id="c-person-id", display_name="Carol", handle=handle)

    def test_an_unknown_handle_gives_none_and_a_warning_naming_it(
        self, notion_adapter: NotionAdapter, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.WARNING):
            account = asyncio.run(notion_adapter.find_account("nobody"))

        assert account is None
        assert any("nobody" in record.getMessage() for record in caplog.records if record.levelno == logging.WARNING)

    def test_the_assignee_is_read_back_and_survives_a_move_and_a_close(self, notion_adapter: NotionAdapter) -> None:
        created = self._create(notion_adapter, BoardItemKind.TICKET, "T4.14")
        assert created.tool_id
        carol = ToolAccount(id="c-person-id", display_name="Carol")

        asyncio.run(notion_adapter.assign(created.tool_id, carol))
        assert self._read(notion_adapter, created.tool_id).assignee == carol
        asyncio.run(notion_adapter.move_item(created.tool_id, TicketState.RUNNING))
        assert self._read(notion_adapter, created.tool_id).assignee == carol
        asyncio.run(notion_adapter.close_item(created.tool_id))
        closed = self._read(notion_adapter, created.tool_id)

        assert closed.assignee == carol
        assert closed.closed is True

    def test_assign_and_unassign_degrade_on_a_database_with_no_people_property(
        self, notion_adapter_without_relation: NotionAdapter
    ) -> None:
        created = self._create(notion_adapter_without_relation, BoardItemKind.TICKET, "T4.14")
        assert created.tool_id

        assigned = asyncio.run(
            notion_adapter_without_relation.assign(created.tool_id, ToolAccount(id="c-person-id", display_name="Carol"))
        )
        unassigned = asyncio.run(notion_adapter_without_relation.unassign(created.tool_id))

        assert isinstance(assigned, Degradation)
        assert isinstance(unassigned, Degradation)

    def test_milestones_degrade_because_notion_has_none(self, notion_adapter: NotionAdapter) -> None:
        ensured = asyncio.run(notion_adapter.ensure_milestone("M1"))
        closed = asyncio.run(notion_adapter.close_milestone("M1"))

        assert isinstance(ensured, Degradation)
        assert ensured.operation == "ensure_milestone"
        assert isinstance(closed, Degradation)
        assert closed.operation == "close_milestone"

    def test_ensure_labels_adds_only_the_missing_options_and_then_nothing(
        self, stand_in: NotionStandIn, notion_adapter: NotionAdapter
    ) -> None:
        assert asyncio.run(notion_adapter.ensure_labels(["alpha", "beta"])) is None
        patches = len(self._patches(stand_in))
        assert asyncio.run(notion_adapter.ensure_labels(["alpha", "beta"])) is None

        assert patches == 1
        assert len(self._patches(stand_in)) == patches

    def test_an_update_keeps_the_label_already_on_the_page_and_adds_the_new_one(
        self, notion_adapter: NotionAdapter
    ) -> None:
        created = asyncio.run(
            notion_adapter.create_item(BoardItemKind.TICKET, "T4.14", "A title", "A body", ["alpha"], None)
        )
        assert isinstance(created, BoardItem)
        assert created.tool_id
        asyncio.run(notion_adapter.ensure_labels(["beta"]))

        asyncio.run(notion_adapter.update_item(created.tool_id, "A new title", "A body", ["beta"]))
        item = self._read(notion_adapter, created.tool_id)

        assert item.labels == ["alpha", "beta"]
        assert item.title.startswith("T4.14")

    def test_the_access_check_gives_the_bot_with_no_granted_permission(self, notion_adapter: NotionAdapter) -> None:
        check = asyncio.run(notion_adapter.check_access())

        assert isinstance(check, AccessCheck)
        assert check.account is not None
        assert check.account.display_name == "Harness-Scaffold"
        assert check.granted == []
        assert check.needed == list(NotionAdapter.NEEDED)

    def test_the_project_and_the_board_url_are_the_database_name_and_url(self, notion_adapter: NotionAdapter) -> None:
        board = asyncio.run(notion_adapter.ensure_project())

        assert isinstance(board, ProjectBoard)
        assert board.tool_id == NotionStandIn.DATABASE_ID
        assert board.name
        assert board.url
        assert notion_adapter.board_url() == board.url

    def test_the_board_url_sends_no_request_and_is_unknown_before_the_schema_is_read(
        self, stand_in: NotionStandIn, notion_adapter: NotionAdapter
    ) -> None:
        assert notion_adapter.board_url() is None
        assert stand_in.calls == []
