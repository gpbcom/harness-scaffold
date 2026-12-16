from __future__ import annotations

# Standard library imports
from typing import Callable, Iterator, List, Optional

# Third-party imports
import pytest

# First-party imports
from tests.contract.pm.jira.api.server import RecordedJiraApi


@pytest.fixture(autouse=True)
def no_proxy(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def start_api() -> Iterator[Callable[..., RecordedJiraApi]]:
    started: List[RecordedJiraApi] = []

    def start(
        workflow: str = "open",
        initiative: bool = True,
        missing_statuses: Optional[List[str]] = None,
        refuse_parent: bool = False,
        rate_limited: int = 0,
        granted: Optional[List[str]] = None,
        page_size: int = 50,
    ) -> RecordedJiraApi:
        api = RecordedJiraApi(workflow, initiative, missing_statuses, refuse_parent, rate_limited, granted, page_size)
        api.start()
        started.append(api)
        return api

    yield start
    for api in started:
        api.stop()


@pytest.fixture
def api(start_api: Callable[..., RecordedJiraApi]) -> RecordedJiraApi:
    return start_api()
