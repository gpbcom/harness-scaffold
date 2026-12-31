from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, Iterator, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
from hscaffold.extension.adapter.pm.trello.trello import TrelloAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.board.item.item import BoardItem
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import BoardItemKind
from tests.contract.pm.trello.server.server import TrelloStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


@pytest.fixture
def column_mapping() -> ColumnMapping:
    return ColumnMapping(
        backlog="Backlog",
        ready="Ready",
        planned="Planned",
        running="Running",
        in_review="In review",
        done="Done",
    )


@pytest.fixture
def trello_stand_in() -> Iterator[TrelloStandIn]:
    server = TrelloStandIn()
    server.listen()
    yield server
    server.close()


@pytest.fixture
def trello_store() -> CredentialStore:
    return CredentialStore(
        environment={"HSCAFFOLD_TRELLO_KEY_TOKEN": TrelloStandIn.KEY, "HSCAFFOLD_TRELLO_TOKEN": TrelloStandIn.TOKEN},
        backend=StandInKeyring(),
        masks=[],
    )


@pytest.fixture
def trello_api(trello_store: CredentialStore, trello_stand_in: TrelloStandIn) -> TrelloApi:
    return TrelloApi(store=trello_store, base_url=trello_stand_in.url, retry_wait_s=0.0)


@pytest.fixture
def trello_project() -> ProjectManagementConfig:
    return ProjectManagementConfig(tool=ProjectManagementTool.TRELLO, project=TrelloStandIn.BOARD_NAME)


@pytest.fixture
def trello_adapter(
    trello_project: ProjectManagementConfig, column_mapping: ColumnMapping, trello_api: TrelloApi
) -> TrelloAdapter:
    return TrelloAdapter(project=trello_project, mapping=column_mapping, api=trello_api)


@pytest.fixture
def stand_in_with_lists() -> Iterator[Callable[[List[str]], TrelloStandIn]]:
    started: List[TrelloStandIn] = []

    def build(lists: List[str]) -> TrelloStandIn:
        server = TrelloStandIn(lists=lists)
        server.listen()
        started.append(server)
        return server

    yield build
    for server in started:
        server.close()


@pytest.fixture
def adapter_on(
    trello_store: CredentialStore, trello_project: ProjectManagementConfig, column_mapping: ColumnMapping
) -> Callable[[TrelloStandIn], TrelloAdapter]:
    def build(server: TrelloStandIn) -> TrelloAdapter:
        api = TrelloApi(store=trello_store, base_url=server.url, retry_wait_s=0.0)
        return TrelloAdapter(project=trello_project, mapping=column_mapping, api=api)

    return build


@pytest.fixture
def new_card(trello_adapter: TrelloAdapter) -> Callable[..., BoardItem]:
    def build(
        roadmap_id: str = "T4.13",
        title: str = "Trello adapter",
        kind: BoardItemKind = BoardItemKind.TICKET,
        labels: Optional[List[str]] = None,
        adapter: Optional[TrelloAdapter] = None,
    ) -> BoardItem:
        made = adapter if adapter else trello_adapter
        created = asyncio.run(made.create_item(kind, roadmap_id, title, "A body.", labels if labels else [], None))
        assert isinstance(created, BoardItem)
        return created

    return build


@pytest.fixture
def card_count() -> Callable[[TrelloStandIn, str, str], int]:
    def count(server: TrelloStandIn, method: str, path: str) -> int:
        return len([call for call in server.calls if call[0] == method and call[1].split("?")[0] == path])

    return count
