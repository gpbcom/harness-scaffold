from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Iterator

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab


@pytest.fixture
def gitlab_token(monkeypatch: pytest.MonkeyPatch) -> str:
    value = "glpat-recorded-token"
    monkeypatch.setenv("HSCAFFOLD_GITLAB_TOKEN", value)
    return value


@pytest.fixture
def recorded_gitlab() -> Iterator[RecordedGitLab]:
    server = RecordedGitLab(Path(__file__).resolve().parent / "cassette" / "contract.yaml")
    server.start()
    yield server
    server.stop()


@pytest.fixture
def gitlab_config(recorded_gitlab: RecordedGitLab) -> GitConfig:
    return GitConfig.model_validate({"host": "gitlab", "site": recorded_gitlab.url, "repository": "hscaffold/demo"})


@pytest.fixture
def recorded_comments() -> Iterator[RecordedGitLab]:
    server = RecordedGitLab(Path(__file__).resolve().parent / "cassette" / "comment.yaml")
    server.start()
    yield server
    server.stop()


@pytest.fixture
def comments_config(recorded_comments: RecordedGitLab) -> GitConfig:
    return GitConfig.model_validate({"host": "gitlab", "site": recorded_comments.url, "repository": "hscaffold/demo"})
