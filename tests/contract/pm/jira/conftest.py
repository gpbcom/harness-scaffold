from __future__ import annotations

# Standard library imports
from typing import Callable, Dict, Iterator, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from tests.contract.pm.jira.api.server import RecordedJiraApi


@pytest.fixture(autouse=True)
def no_proxy(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def jira_api() -> Iterator[RecordedJiraApi]:
    api = RecordedJiraApi()
    api.start()
    yield api
    api.stop()


@pytest.fixture
def jira_api_with() -> Iterator[Callable[..., RecordedJiraApi]]:
    started: List[RecordedJiraApi] = []

    def build(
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

    yield build
    for api in started:
        api.stop()


@pytest.fixture
def jira_mapping() -> ColumnMapping:
    return ColumnMapping(
        backlog="Backlog",
        ready="Selected for development",
        planned="Planned",
        running="In progress",
        in_review="In review",
        done="Done",
    )


@pytest.fixture
def jira_environment() -> Dict[str, str]:
    return {"HSCAFFOLD_JIRA_TOKEN": "bot@example.com:jira-api-token-7c1e9a"}
