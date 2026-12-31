from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.trello.trello import TrelloAdapter
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import (
    SEProjectToolClaimedError,
    SEProjectToolError,
    SEProjectToolUnauthorizedError,
)
from tests.contract.pm.contract import PmAdapterContract
from tests.contract.pm.trello.server.server import TrelloStandIn


class TestTrelloSecrets:
    def _leaks(self, texts: List[str]) -> List[str]:
        return [text for text in texts if TrelloStandIn.KEY in text or TrelloStandIn.TOKEN in text]

    def _records(self, caplog: pytest.LogCaptureFixture) -> List[str]:
        return [f"{record.getMessage()} {record.exc_text or ''}" for record in caplog.records]

    def test_neither_the_key_nor_the_token_appears_in_a_log_line_during_the_contract_run(
        self, trello_adapter: TrelloAdapter, caplog: pytest.LogCaptureFixture
    ) -> None:
        contract = PmAdapterContract()
        with caplog.at_level(logging.DEBUG, logger="hscaffold"):
            contract.check_interface_version(trello_adapter)
            contract.check_create_twice(trello_adapter)
            contract.check_link(trello_adapter)
            contract.check_move_uses_mapping(trello_adapter)
            contract.check_assignee(trello_adapter)
            contract.check_second_claim(trello_adapter)
            contract.check_file_issue_twice(trello_adapter)
            contract.check_degradations(trello_adapter)

        assert caplog.records
        assert self._leaks(self._records(caplog)) == []

    def test_neither_the_key_nor_the_token_appears_in_a_returned_model(self, trello_adapter: TrelloAdapter) -> None:
        item = asyncio.run(
            trello_adapter.create_item(BoardItemKind.TICKET, "T9.01", "A title", "A body", ["a-label"], None)
        )
        assert isinstance(item, BoardItem)
        other = asyncio.run(trello_adapter.create_item(BoardItemKind.TICKET, "T9.02", "Another", "A body", [], None))
        assert isinstance(other, BoardItem)
        assert item.tool_id is not None
        assert other.tool_id is not None
        answers = [
            trello_adapter.describe(),
            asyncio.run(trello_adapter.check_access()),
            asyncio.run(trello_adapter.ensure_project()),
            item,
            asyncio.run(trello_adapter.read_item(item.tool_id)),
            asyncio.run(trello_adapter.move_item(item.tool_id, TicketState.READY)),
            asyncio.run(trello_adapter.link(LinkKind.PARENT, item.tool_id, other.tool_id)),
            asyncio.run(trello_adapter.assign(item.tool_id, PmAdapterContract.ACCOUNT_A)),
            asyncio.run(trello_adapter.close_item(item.tool_id)),
            asyncio.run(trello_adapter.file_issue("A bug", "Body", [], "abc", FiledIssueKind.BUG)),
            asyncio.run(trello_adapter.find_account("accounta")),
        ]
        answers.extend(asyncio.run(trello_adapter.list_items()))

        texts = [answer.model_dump_json() for answer in answers if answer is not None]

        assert self._leaks(texts) == []

    def test_neither_the_key_nor_the_token_appears_in_a_claim_error(self, trello_adapter: TrelloAdapter) -> None:
        item = asyncio.run(trello_adapter.create_item(BoardItemKind.TICKET, "T9.01", "A title", "A body", [], None))
        assert isinstance(item, BoardItem)
        assert item.tool_id is not None
        asyncio.run(trello_adapter.assign(item.tool_id, PmAdapterContract.ACCOUNT_A))

        with pytest.raises(SEProjectToolClaimedError) as caught:
            asyncio.run(trello_adapter.assign(item.tool_id, PmAdapterContract.ACCOUNT_B))

        assert self._leaks([str(caught.value)]) == []

    def test_neither_the_key_nor_the_token_appears_in_a_refused_credentials_error_or_log(
        self, trello_stand_in: TrelloStandIn, trello_adapter: TrelloAdapter, caplog: pytest.LogCaptureFixture
    ) -> None:
        trello_stand_in.refuse_credentials()

        with (
            caplog.at_level(logging.DEBUG, logger="hscaffold"),
            pytest.raises(SEProjectToolUnauthorizedError) as caught,
        ):
            asyncio.run(trello_adapter.check_access())

        assert isinstance(caught.value, SEProjectToolError)
        assert self._leaks([str(caught.value), *self._records(caplog)]) == []
