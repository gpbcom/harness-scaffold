from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.pm.gitlab.client.client import GitLabIssueClient
from hscaffold.extension.adapter.pm.gitlab.gitlab import GitLabIssueAdapter
from hscaffold.model.core.config.pm.config import ProjectManagementConfig
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from tests.contract.pm.gitlab.fake.server import GitLabStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


@pytest.fixture
def gitlab_recording() -> Path:
    return Path(__file__).parent / "recording" / "project.json"


@pytest.fixture
def gitlab_stand_in(gitlab_recording: Path) -> Iterator[GitLabStandIn]:
    stand_in = GitLabStandIn(gitlab_recording)
    stand_in.listen()
    yield stand_in
    stand_in.close()


@pytest.fixture
def gitlab_store() -> CredentialStore:
    return CredentialStore(
        environment={"HSCAFFOLD_GITLAB_TOKEN": GitLabStandIn.TOKEN}, backend=StandInKeyring(), masks=[]
    )


@pytest.fixture
def gitlab_project(gitlab_stand_in: GitLabStandIn) -> ProjectManagementConfig:
    return ProjectManagementConfig.model_validate(
        {"tool": "gitlab", "site": gitlab_stand_in.url, "project": GitLabStandIn.PROJECT}
    )


@pytest.fixture
def gitlab_client(gitlab_stand_in: GitLabStandIn, gitlab_store: CredentialStore) -> GitLabIssueClient:
    return GitLabIssueClient(
        site=gitlab_stand_in.url, project=GitLabStandIn.PROJECT, store=gitlab_store, retry_wait_s=0.0
    )


@pytest.fixture
def gitlab_adapter(
    gitlab_project: ProjectManagementConfig, column_mapping: ColumnMapping, gitlab_client: GitLabIssueClient
) -> GitLabIssueAdapter:
    return GitLabIssueAdapter(project=gitlab_project, mapping=column_mapping, client=gitlab_client)


@pytest.fixture
def scoped_mapping() -> ColumnMapping:
    return ColumnMapping(
        backlog="Open",
        ready="status::ready",
        planned="status::planned",
        running="status::running",
        in_review="status::in-review",
        done="Closed",
    )
