from __future__ import annotations

# Standard library imports
from typing import Callable, Dict, Iterator, Optional

# Third-party imports
import pytest
from keyring.backend import KeyringBackend

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.notion.client.client import NotionClient
from tests.contract.pm.notion.server.server import NotionStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


@pytest.fixture
def stand_in() -> Iterator[NotionStandIn]:
    server = NotionStandIn()
    server.listen()
    try:
        yield server
    finally:
        server.close()


@pytest.fixture
def store() -> CredentialStore:
    return CredentialStore(
        environment={"HSCAFFOLD_NOTION_TOKEN": NotionStandIn.TOKEN}, backend=StandInKeyring(), masks=[]
    )


@pytest.fixture
def client(stand_in: NotionStandIn, store: CredentialStore) -> NotionClient:
    return NotionClient(api_url=stand_in.url, credentials=store, timeout_s=5)


@pytest.fixture
def client_with() -> Callable[[str, Dict[str, str], Optional[KeyringBackend]], NotionClient]:
    def build(api_url: str, environment: Dict[str, str], backend: Optional[KeyringBackend] = None) -> NotionClient:
        store = CredentialStore(environment=environment, backend=backend if backend else StandInKeyring(), masks=[])
        return NotionClient(api_url=api_url, credentials=store, timeout_s=5)

    return build
