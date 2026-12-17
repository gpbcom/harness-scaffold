from __future__ import annotations

# Standard library imports
from typing import Dict, Iterator, Type

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from tests.contract.git.host.github.replay.server import GitHubReplay


@pytest.fixture
def replay() -> Iterator[GitHubReplay]:
    server = GitHubReplay(GitHubReplay.load("contract"))
    server.listen()
    yield server
    server.close()


@pytest.fixture
def token(monkeypatch: pytest.MonkeyPatch) -> str:
    value = "ghp_recorded0000000000000000000000000000"
    monkeypatch.setenv("HSCAFFOLD_GITHUB_TOKEN", value)
    return value


@pytest.fixture
def harness_config(replay: GitHubReplay) -> HarnessConfig:
    data: Dict[str, JsonValue] = {
        "project": {"name": "demo"},
        "languages": ["fake"],
        "git": {"host": "github", "site": replay.site, "repository": "octo/demo"},
        "project-management": {"tool": "none"},
        "ai-tools": [{"id": "claude-code", "scope": "project"}],
    }
    return HarnessConfig.model_validate(data)


@pytest.fixture
def git_config(harness_config: HarnessConfig) -> GitConfig:
    return harness_config.git


@pytest.fixture
def github_class() -> Type[GitHubAdapter]:
    return GitHubAdapter
