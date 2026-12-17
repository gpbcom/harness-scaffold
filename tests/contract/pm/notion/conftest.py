from __future__ import annotations

# Standard library imports
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.notion.client.client import NotionClient
from hscaffold.extension.adapter.pm.notion.notion import NotionAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.core.config.pm.enums import ProjectManagementTool
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from tests.contract.pm.notion.server.server import NotionStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


@pytest.fixture
def stand_in() -> Iterator[NotionStandIn]:
    server = NotionStandIn()
    server.listen()
    yield server
    server.close()


@pytest.fixture
def stand_in_without_relation() -> Iterator[NotionStandIn]:
    server = NotionStandIn("database-without-relation.json")
    server.listen()
    yield server
    server.close()


@pytest.fixture
def notion_store() -> CredentialStore:
    return CredentialStore(
        environment={"HSCAFFOLD_NOTION_TOKEN": NotionStandIn.TOKEN}, backend=StandInKeyring(), masks=[]
    )


@pytest.fixture
def notion_mapping() -> ColumnMapping:
    return ColumnMapping(
        backlog="Backlog", ready="Ready", planned="Planned", running="Running", in_review="In review", done="Done"
    )


@pytest.fixture
def notion_project() -> ProjectManagementConfig:
    return ProjectManagementConfig(tool=ProjectManagementTool.NOTION, project=NotionStandIn.DATABASE_ID)


@pytest.fixture
def notion_adapter(
    stand_in: NotionStandIn,
    notion_store: CredentialStore,
    notion_mapping: ColumnMapping,
    notion_project: ProjectManagementConfig,
) -> NotionAdapter:
    client = NotionClient(api_url=stand_in.url, credentials=notion_store, timeout_s=5)
    return NotionAdapter(project=notion_project, mapping=notion_mapping, client=client)


@pytest.fixture
def notion_adapter_without_relation(
    stand_in_without_relation: NotionStandIn,
    notion_store: CredentialStore,
    notion_mapping: ColumnMapping,
    notion_project: ProjectManagementConfig,
) -> NotionAdapter:
    client = NotionClient(api_url=stand_in_without_relation.url, credentials=notion_store, timeout_s=5)
    return NotionAdapter(project=notion_project, mapping=notion_mapping, client=client)
