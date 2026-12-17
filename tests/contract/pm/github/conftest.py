from __future__ import annotations

# Standard library imports
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.github.client.client import GitHubApiClient
from hscaffold.extension.adapter.pm.github.github import GitHubProjectAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from tests.contract.pm.github.recording.api import RecordedGitHubApi
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


@pytest.fixture
def token() -> str:
    return "ghp_" + "aB3dE5fG7hJ9kL1mN3pQ5rS7tU9vW1xY3zA5"


@pytest.fixture
def recorded_api() -> Iterator[RecordedGitHubApi]:
    api = RecordedGitHubApi()
    api.start()
    yield api
    api.stop()


@pytest.fixture
def credential_store(token: str) -> CredentialStore:
    return CredentialStore(environment={"HSCAFFOLD_GITHUB_TOKEN": token}, backend=StandInKeyring(), masks=[])


@pytest.fixture
def github_client(recorded_api: RecordedGitHubApi, credential_store: CredentialStore) -> GitHubApiClient:
    return GitHubApiClient(recorded_api.graphql_url, recorded_api.rest_url, store=credential_store)


@pytest.fixture
def project_config(recorded_api: RecordedGitHubApi) -> ProjectManagementConfig:
    return ProjectManagementConfig.model_validate(
        {"tool": "github-projects", "site": recorded_api.site, "project": "Roadmap"}
    )


@pytest.fixture
def github_adapter(
    project_config: ProjectManagementConfig, column_mapping: ColumnMapping, github_client: GitHubApiClient
) -> GitHubProjectAdapter:
    return GitHubProjectAdapter(project=project_config, mapping=column_mapping, client=github_client)
