from __future__ import annotations

# Standard library imports
import asyncio

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
from hscaffold.extension.adapter.pm.trello.trello import TrelloAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolColumnError, SEProjectToolTransitionError
from tests.contract.pm.contract import PmAdapterContract
from tests.contract.pm.trello.server.server import TrelloStandIn


class TestTrelloWorkflow:
    def _created(self, adapter: TrelloAdapter) -> str:
        item = asyncio.run(adapter.create_item(BoardItemKind.TICKET, "T9.01", "A title", "A body", [], None))
        assert isinstance(item, BoardItem)
        assert item.tool_id is not None
        return item.tool_id

    def test_a_workflow_that_forbids_a_move_still_passes_the_move_check(
        self, trello_stand_in: TrelloStandIn, trello_adapter: TrelloAdapter
    ) -> None:
        trello_stand_in.forbid_move("Done")

        PmAdapterContract().check_move_uses_mapping(trello_adapter)

    def test_a_forbidden_move_raises_a_transition_error_and_leaves_the_card_in_its_list(
        self, trello_stand_in: TrelloStandIn, trello_adapter: TrelloAdapter
    ) -> None:
        tool_id = self._created(trello_adapter)
        trello_stand_in.forbid_move("Done")

        with pytest.raises(SEProjectToolTransitionError) as caught:
            asyncio.run(trello_adapter.move_item(tool_id, TicketState.DONE))

        item = asyncio.run(trello_adapter.read_item(tool_id))
        assert caught.value.adapter_id == "trello"
        assert isinstance(item, BoardItem)
        assert item.column == TicketState.BACKLOG

    def test_a_board_without_the_review_list_is_named_by_check_columns(
        self, trello_store: CredentialStore, trello_project: ProjectManagementConfig, column_mapping: ColumnMapping
    ) -> None:
        stand_in = TrelloStandIn(lists=["Backlog", "Ready", "Planned", "Running", "Done"])
        stand_in.listen()
        try:
            api = TrelloApi(store=trello_store, base_url=stand_in.url, retry_wait_s=0.0)
            adapter = TrelloAdapter(project=trello_project, mapping=column_mapping, api=api)

            missing = asyncio.run(adapter.check_columns(column_mapping))
        finally:
            stand_in.close()

        assert missing == [TicketState.IN_REVIEW]

    def test_moving_to_a_missing_list_raises_a_column_error_and_creates_no_list(
        self, trello_store: CredentialStore, trello_project: ProjectManagementConfig, column_mapping: ColumnMapping
    ) -> None:
        stand_in = TrelloStandIn(lists=["Backlog", "Ready", "Planned", "Running", "Done"])
        stand_in.listen()
        try:
            api = TrelloApi(store=trello_store, base_url=stand_in.url, retry_wait_s=0.0)
            adapter = TrelloAdapter(project=trello_project, mapping=column_mapping, api=api)
            tool_id = self._created(adapter)

            with pytest.raises(SEProjectToolColumnError):
                asyncio.run(adapter.move_item(tool_id, TicketState.IN_REVIEW))

            posted = [path for method, path in stand_in.calls if method == "POST" and path.startswith("/1/lists")]
            names = stand_in.list_names()
        finally:
            stand_in.close()

        assert posted == []
        assert "In review" not in names
