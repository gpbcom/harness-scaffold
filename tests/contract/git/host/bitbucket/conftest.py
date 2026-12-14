from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable, Iterator, List

# Third-party imports
import pytest

# First-party imports
from tests.contract.git.host.bitbucket.fake.adapter.adapter import RecordedBitbucketHost
from tests.contract.git.host.bitbucket.fake.server.server import RecordedBitbucketServer


@pytest.fixture
def serve(monkeypatch: pytest.MonkeyPatch) -> Iterator[Callable[[str], RecordedBitbucketServer]]:
    started: List[RecordedBitbucketServer] = []

    def start(name: str) -> RecordedBitbucketServer:
        server = RecordedBitbucketServer(Path(__file__).resolve().parent / "recording" / f"{name}.yaml")
        server.listen()
        started.append(server)
        monkeypatch.setattr(RecordedBitbucketHost, "SITE_URL", server.url)
        return server

    yield start
    for server in started:
        server.close()
