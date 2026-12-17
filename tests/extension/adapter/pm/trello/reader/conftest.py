from __future__ import annotations

# Standard library imports
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.trello.client.client import TrelloApi
from tests.contract.pm.trello.server.server import TrelloStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


@pytest.fixture
def trello_stand_in() -> Iterator[TrelloStandIn]:
    server = TrelloStandIn()
    server.listen()
    try:
        yield server
    finally:
        server.close()


@pytest.fixture
def trello_store() -> CredentialStore:
    return CredentialStore(
        environment={
            "HSCAFFOLD_TRELLO_KEY_TOKEN": TrelloStandIn.KEY,
            "HSCAFFOLD_TRELLO_TOKEN": TrelloStandIn.TOKEN,
        },
        backend=StandInKeyring(),
        masks=[],
    )


@pytest.fixture
def trello_api(trello_store: CredentialStore, trello_stand_in: TrelloStandIn) -> TrelloApi:
    return TrelloApi(store=trello_store, base_url=trello_stand_in.url, retry_wait_s=0.0)
