from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from tests.contract.pm.gitlab.fake.server import GitLabStandIn
from tests.core.credential.keyring.stand_in_keyring import StandInKeyring


@pytest.fixture
def gitlab_stand_in() -> Iterator[GitLabStandIn]:
    recording = Path(__file__).parents[4] / "contract" / "pm" / "gitlab" / "recording" / "project.json"
    stand_in = GitLabStandIn(recording)
    stand_in.listen()
    yield stand_in
    stand_in.close()


@pytest.fixture
def gitlab_store() -> CredentialStore:
    return CredentialStore(
        environment={"HSCAFFOLD_GITLAB_TOKEN": GitLabStandIn.TOKEN}, backend=StandInKeyring(), masks=[]
    )
