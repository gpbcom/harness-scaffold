from __future__ import annotations

# Standard library imports
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
from hscaffold.extension.adapter.pm.trello.trello import TrelloAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from tests.contract.pm.trello.server.server import TrelloStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


@pytest.fixture
def trello_stand_in() -> Iterator[TrelloStandIn]:
    stand_in = TrelloStandIn()
    stand_in.listen()
    yield stand_in
    stand_in.close()


@pytest.fixture
def trello_store() -> CredentialStore:
    environment = {"HSCAFFOLD_TRELLO_KEY_TOKEN": TrelloStandIn.KEY, "HSCAFFOLD_TRELLO_TOKEN": TrelloStandIn.TOKEN}
    return CredentialStore(environment=environment, backend=StandInKeyring(), masks=[])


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
