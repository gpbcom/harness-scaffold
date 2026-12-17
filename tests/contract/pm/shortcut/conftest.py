from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.shortcut.client.client import ShortcutRestClient
from hscaffold.extension.adapter.pm.shortcut.shortcut import ShortcutAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from tests.contract.pm.shortcut.fake.server import ShortcutStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


@pytest.fixture
def shortcut_recording() -> Path:
    return Path(__file__).parent / "recording" / "workspace.json"


@pytest.fixture
def shortcut_stand_in(shortcut_recording: Path) -> Iterator[ShortcutStandIn]:
    stand_in = ShortcutStandIn(shortcut_recording)
    stand_in.listen()
    yield stand_in
    stand_in.close()


@pytest.fixture
def shortcut_store() -> CredentialStore:
    return CredentialStore(
        environment={"HSCAFFOLD_SHORTCUT_TOKEN": ShortcutStandIn.TOKEN}, backend=StandInKeyring(), masks=[]
    )


@pytest.fixture
def shortcut_project() -> ProjectManagementConfig:
    return ProjectManagementConfig.model_validate({"tool": "shortcut", "project": "eng"})


@pytest.fixture
def shortcut_client(shortcut_stand_in: ShortcutStandIn, shortcut_store: CredentialStore) -> ShortcutRestClient:
    return ShortcutRestClient(endpoint=shortcut_stand_in.url, store=shortcut_store, retry_wait_s=0.0)


@pytest.fixture
def shortcut_adapter(
    shortcut_project: ProjectManagementConfig, column_mapping: ColumnMapping, shortcut_client: ShortcutRestClient
) -> ShortcutAdapter:
    return ShortcutAdapter(project=shortcut_project, mapping=column_mapping, client=shortcut_client)
