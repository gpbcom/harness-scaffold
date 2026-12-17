from __future__ import annotations

from pathlib import Path
from typing import Callable, Dict, Iterator, List

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.model.core.config.harness.config.config import HarnessConfig
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab

TOKEN = "glpat-recorded-token"
CASSETTES = Path(__file__).resolve().parent / "cassette"


@pytest.fixture(autouse=True)
def gitlab_token(monkeypatch: pytest.MonkeyPatch) -> str:
    monkeypatch.setenv("HSCAFFOLD_GITLAB_TOKEN", TOKEN)
    return TOKEN


@pytest.fixture
def serve(tmp_path: Path) -> Iterator[Callable[[str], RecordedGitLab]]:
    """Start a recorded GitLab on a cassette of this folder, or on an inline one named ``status-<code>``."""
    started: List[RecordedGitLab] = []

    def start(name: str) -> RecordedGitLab:
        cassette = CASSETTES / f"{name}.yaml"
        if name.startswith("status-"):
            status = int(name.split("-")[1])
            cassette = tmp_path / f"{name}.yaml"
            interactions = [
                {
                    "method": "GET",
                    "path": "/api/v4/user",
                    "responses": [{"status": 200, "body": {"id": 42, "username": "demo"}}],
                },
                {
                    "method": "GET",
                    "path": "/api/v4/personal_access_tokens/self",
                    "responses": [{"status": status, "body": {"message": "no"}}],
                },
            ]
            cassette.write_text(yaml.safe_dump({"interactions": interactions}), encoding="utf-8")
        server = RecordedGitLab(cassette)
        server.start()
        started.append(server)
        return server

    yield start
    for server in started:
        server.stop()


@pytest.fixture
def config_for() -> Callable[[str], HarnessConfig]:
    def build(site: str) -> HarnessConfig:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["fake"],
            "git": {"host": "gitlab", "site": site, "repository": "hscaffold/demo"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }
        return HarnessConfig.model_validate(data)

    return build
