from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.linear.client.client import LinearGraphqlClient
from hscaffold.extension.adapter.pm.linear.linear import LinearAdapter
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from tests.contract.pm.linear.fake.server import LinearStandIn
from tests.contract.pm.recorded.tools import RecordedTools
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


@pytest.fixture
def linear_recording() -> Path:
    return Path(__file__).parent / "recording" / "workspace.json"


@pytest.fixture
def linear_stand_in(linear_recording: Path) -> Iterator[LinearStandIn]:
    stand_in = LinearStandIn(linear_recording)
    stand_in.listen()
    yield stand_in
    stand_in.close()


@pytest.fixture
def linear_store() -> CredentialStore:
    return CredentialStore(
        environment={"HSCAFFOLD_LINEAR_TOKEN": LinearStandIn.TOKEN}, backend=StandInKeyring(), masks=[]
    )


@pytest.fixture
def linear_project() -> ProjectManagementConfig:
    return ProjectManagementConfig.model_validate({"tool": "linear", "project": "ENG"})


@pytest.fixture
def linear_client(linear_stand_in: LinearStandIn, linear_store: CredentialStore) -> LinearGraphqlClient:
    return LinearGraphqlClient(endpoint=linear_stand_in.url, store=linear_store, retry_wait_s=0.0)


@pytest.fixture
def linear_adapter(
    linear_project: ProjectManagementConfig, column_mapping: ColumnMapping, linear_client: LinearGraphqlClient
) -> LinearAdapter:
    return LinearAdapter(project=linear_project, mapping=column_mapping, client=linear_client)


@pytest.fixture
def recorded_tools() -> Iterator[RecordedTools]:
    tools = RecordedTools()
    yield tools
    tools.close()


@pytest.fixture
def adapter(column_mapping: ColumnMapping, recorded_tools: RecordedTools) -> ProjectToolAdapter:
    return recorded_tools.build(LinearAdapter, column_mapping)
