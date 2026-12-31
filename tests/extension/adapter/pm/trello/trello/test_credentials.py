from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import ClassVar, Dict, Iterator, List, Optional, Tuple, Union

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
from hscaffold.extension.adapter.pm.trello.trello import TrelloAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.access.check.check import AccessCheck
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind, FiledIssueKind, LinkKind, TicketState
from hscaffold.model.extension.adapter.pm.exception import SEProjectToolRefusedError, SEProjectToolUnauthorizedError
from hscaffold.model.extension.adapter.pm.tool.account.account import ToolAccount
from tests.contract.pm.trello.server.server import TrelloStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


class TestTrelloAdapterCredentials:
    ITEM_ARGUMENTS: ClassVar[
        Tuple[
            Tuple[
                str,
                Tuple[
                    Union[str, BoardItemKind, LinkKind, TicketState, FiledIssueKind, ToolAccount, List[str], None], ...
                ],
            ],
            ...,
        ]
    ] = (
        ("ensure_project", ()),
        ("columns", ()),
        ("create_item", (BoardItemKind.TICKET, "T9.01", "T9.01 A ticket", "Body.", [], None)),
        ("update_item", ("card-1", "T9.01 A ticket", "Body.", [])),
        ("read_item", ("card-1",)),
        ("link", (LinkKind.PARENT, "card-1", "card-2")),
        ("move_item", ("card-1", TicketState.READY)),
        ("close_item", ("card-1",)),
        ("ensure_milestone", ("Phase 1",)),
        ("close_milestone", ("Phase 1",)),
        ("ensure_labels", (["one"],)),
        ("assign", ("card-1", ToolAccount(id="account-a", display_name="Account A", handle="accounta"))),
        ("unassign", ("card-1",)),
        ("remove_label", ("card-1", "one")),
        ("file_issue", ("A bug", "Body.", [], "fingerprint-1", FiledIssueKind.BUG)),
    )

    @pytest.fixture
    def read_only_adapter(
        self, trello_store: CredentialStore, column_mapping: ColumnMapping, trello_project: ProjectManagementConfig
    ) -> Iterator[Tuple[TrelloAdapter, TrelloStandIn]]:
        stand_in = TrelloStandIn(write=False)
        stand_in.listen()
        try:
            api = TrelloApi(store=trello_store, base_url=stand_in.url, retry_wait_s=0.0)
            yield TrelloAdapter(project=trello_project, mapping=column_mapping, api=api), stand_in
        finally:
            stand_in.close()

    @pytest.fixture
    def tokenless_adapter(
        self,
        trello_stand_in: TrelloStandIn,
        column_mapping: ColumnMapping,
        trello_project: ProjectManagementConfig,
    ) -> TrelloAdapter:
        environment: Dict[str, str] = {"HSCAFFOLD_TRELLO_KEY_TOKEN": TrelloStandIn.KEY}
        store = CredentialStore(environment=environment, backend=StandInKeyring(), masks=[])
        api = TrelloApi(store=store, base_url=trello_stand_in.url, retry_wait_s=0.0)
        return TrelloAdapter(project=trello_project, mapping=column_mapping, api=api)

    def test_a_missing_token_is_refused_without_any_call(
        self, tokenless_adapter: TrelloAdapter, trello_stand_in: TrelloStandIn
    ) -> None:
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(tokenless_adapter.check_access())
        text = str(raised.value)
        assert "trello" in text
        assert "hscaffold credentials set trello" in text
        assert TrelloStandIn.KEY not in text
        assert trello_stand_in.calls == []

    def test_refused_credentials_are_unauthorized(
        self, trello_adapter: TrelloAdapter, trello_stand_in: TrelloStandIn
    ) -> None:
        trello_stand_in.refuse_credentials()
        with pytest.raises(SEProjectToolUnauthorizedError) as raised:
            asyncio.run(trello_adapter.check_access())
        assert TrelloStandIn.KEY not in str(raised.value)
        assert TrelloStandIn.TOKEN not in str(raised.value)

    def test_check_access_gives_the_account_and_the_permissions(self, trello_adapter: TrelloAdapter) -> None:
        result = asyncio.run(trello_adapter.check_access())
        assert isinstance(result, AccessCheck)
        assert result.account == ToolAccount(id="account-a", display_name="Account A", handle="accounta")
        assert result.granted == ["read", "write"]
        assert result.needed == ["read", "write"]

    def test_check_access_on_a_read_only_token_grants_read_only(
        self, read_only_adapter: Tuple[TrelloAdapter, TrelloStandIn]
    ) -> None:
        result = asyncio.run(read_only_adapter[0].check_access())
        assert isinstance(result, AccessCheck)
        assert result.granted == ["read"]
        assert result.needed == ["read", "write"]

    def test_neither_the_key_nor_the_token_is_shown_over_a_whole_session(
        self,
        trello_adapter: TrelloAdapter,
        trello_stand_in: TrelloStandIn,
        caplog: pytest.LogCaptureFixture,
    ) -> None:
        secrets = (TrelloStandIn.KEY, TrelloStandIn.TOKEN)
        returned: List[str] = []
        errors: List[str] = []
        with caplog.at_level(logging.DEBUG, logger="hscaffold"):
            access = asyncio.run(trello_adapter.check_access())
            first = asyncio.run(
                trello_adapter.create_item(BoardItemKind.TICKET, "T9.01", "T9.01 One", "Body.", ["one"], None)
            )
            second = asyncio.run(
                trello_adapter.create_item(BoardItemKind.TICKET, "T9.02", "T9.02 Two", "Body.", [], None)
            )
            assert isinstance(first, BoardItem)
            assert isinstance(second, BoardItem)
            assert first.tool_id is not None
            assert second.tool_id is not None
            updated = asyncio.run(trello_adapter.update_item(first.tool_id, "T9.01 One", "New body.", ["two"]))
            read = asyncio.run(trello_adapter.read_item(first.tool_id))
            linked = asyncio.run(trello_adapter.link(LinkKind.PARENT, second.tool_id, first.tool_id))
            moved = asyncio.run(trello_adapter.move_item(first.tool_id, TicketState.READY))
            account = asyncio.run(trello_adapter.find_account("accounta"))
            assert account is not None
            assigned = asyncio.run(trello_adapter.assign(first.tool_id, account))
            filed = asyncio.run(trello_adapter.file_issue("A bug", "Body.", [], "fingerprint-1", FiledIssueKind.BUG))
            trello_stand_in.rate_limit(2)
            listed = asyncio.run(trello_adapter.list_items())
            for model in (access, first, second, updated, read, linked, moved, account, assigned, filed, *listed):
                returned.append(model.model_dump_json())
            with pytest.raises(SEProjectToolRefusedError) as raised:
                asyncio.run(trello_adapter.read_item("card-unknown"))
            errors.append(str(raised.value))
        for secret in secrets:
            assert all(secret not in record.getMessage() for record in caplog.records)
            assert all(secret not in text for text in returned)
            assert all(secret not in text for text in errors)
            assert all(secret not in call_path.partition("?")[2] for _, call_path in trello_stand_in.calls)
        expected = f'OAuth oauth_consumer_key="{TrelloStandIn.KEY}", oauth_token="{TrelloStandIn.TOKEN}"'
        assert trello_stand_in.authorizations
        assert set(trello_stand_in.authorizations) == {expected}

    @pytest.mark.parametrize("project", [None, ProjectManagementConfig(tool=ProjectManagementTool.TRELLO)])
    def test_without_a_board_every_operation_degrades_with_no_call(
        self,
        project: Optional[ProjectManagementConfig],
        trello_api: TrelloApi,
        trello_stand_in: TrelloStandIn,
        column_mapping: ColumnMapping,
    ) -> None:
        unset = TrelloAdapter(project=project, mapping=column_mapping, api=trello_api)
        for name, arguments in self.ITEM_ARGUMENTS:
            result = asyncio.run(getattr(unset, name)(*arguments))
            assert isinstance(result, Degradation), name
            assert result.adapter == "trello"
            assert result.operation == name
            assert result.reason == TrelloAdapter.NO_BOARD
            assert result.instead == TrelloAdapter.NO_BOARD_INSTEAD
        assert asyncio.run(unset.check_columns(column_mapping)) == []
        assert asyncio.run(unset.list_items()) == []
        assert asyncio.run(unset.find_account("accounta")) is None
        assert unset.board_url() is None
        assert trello_stand_in.calls == []

    @pytest.mark.parametrize("project", [None, ProjectManagementConfig(tool=ProjectManagementTool.TRELLO)])
    def test_without_a_board_the_adapter_describes_no_capability(
        self, project: Optional[ProjectManagementConfig], trello_api: TrelloApi, trello_stand_in: TrelloStandIn
    ) -> None:
        description = TrelloAdapter(project=project, api=trello_api).describe()
        assert description.tool_id == "trello"
        assert description.interface_version == "2"
        assert description.capabilities == []
        assert trello_stand_in.calls == []

    def test_without_a_board_check_access_degrades_with_no_credential_read(
        self, trello_stand_in: TrelloStandIn, column_mapping: ColumnMapping
    ) -> None:
        backend = StandInKeyring()
        store = CredentialStore(environment={}, backend=backend, masks=[])
        api = TrelloApi(store=store, base_url=trello_stand_in.url, retry_wait_s=0.0)
        result = asyncio.run(TrelloAdapter(project=None, mapping=column_mapping, api=api).check_access())
        assert isinstance(result, Degradation)
        assert backend.calls == []
        assert trello_stand_in.calls == []
