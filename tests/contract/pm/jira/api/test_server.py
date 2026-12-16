from __future__ import annotations

# Standard library imports
import base64
import json
from typing import Callable, Dict, List, Optional, Tuple, Union
from urllib.error import HTTPError
from urllib.request import Request, urlopen

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from tests.contract.pm.jira.api.server import RecordedJiraApi


class TestRecordedJiraApi:
    @staticmethod
    def _call(
        api: RecordedJiraApi,
        method: str,
        path: str,
        body: Optional[Dict[str, JsonValue]] = None,
        authorised: bool = True,
    ) -> Tuple[int, JsonValue, Dict[str, str]]:
        data = json.dumps(body).encode("utf-8") if body is not None else None
        request = Request(f"{api.site}/rest/api/3{path}", data=data, method=method)
        request.add_header("Content-Type", "application/json")
        if authorised:
            request.add_header(
                "Authorization", "Basic " + base64.b64encode(api.credential().encode("utf-8")).decode("ascii")
            )
        try:
            with urlopen(request, timeout=10) as response:
                raw, status, headers = response.read(), response.status, dict(response.headers)
        except HTTPError as error:
            raw, status, headers = error.read(), error.code, dict(error.headers)
        return status, json.loads(raw) if raw else None, headers

    @staticmethod
    def _at(value: JsonValue, *path: Union[str, int]) -> JsonValue:
        for step in path:
            if (isinstance(value, list) and isinstance(step, int)) or (
                isinstance(value, dict) and isinstance(step, str)
            ):
                value = value[step]  # type: ignore[index]
            else:
                raise AssertionError(f"No {step!r} in {value!r}.")
        return value

    @staticmethod
    def _items(value: JsonValue) -> List[JsonValue]:
        assert isinstance(value, list)
        return value

    @staticmethod
    def _object(value: JsonValue) -> Dict[str, JsonValue]:
        assert isinstance(value, dict)
        return value

    @staticmethod
    def _issue(summary: str = "Title") -> Dict[str, JsonValue]:
        return {"fields": {"project": {"key": "HS"}, "issuetype": {"id": "10003"}, "summary": summary, "labels": ["a"]}}

    def test_a_request_without_credentials_is_refused(self, jira_api: RecordedJiraApi) -> None:
        status, body, _ = self._call(jira_api, "GET", "/myself", authorised=False)
        assert status == 401
        assert body == {"errorMessages": ["Client must be authenticated to access this resource."], "errors": {}}

    def test_the_bot_is_answered_to_myself(self, jira_api: RecordedJiraApi) -> None:
        status, body, _ = self._call(jira_api, "GET", "/myself")
        assert status == 200
        assert self._at(body, "emailAddress") == "bot@example.com"

    def test_a_created_issue_is_read_back_in_the_first_status(self, jira_api: RecordedJiraApi) -> None:
        status, created, _ = self._call(jira_api, "POST", "/issue", self._issue())
        assert status == 201
        assert self._at(created, "key") == "HS-1"
        _, issue, _ = self._call(jira_api, "GET", "/issue/HS-1")
        assert self._at(issue, "fields", "status", "name") == "Backlog"
        assert jira_api.issues["HS-1"] == issue

    def test_an_issue_without_a_summary_is_refused(self, jira_api: RecordedJiraApi) -> None:
        status, body, _ = self._call(jira_api, "POST", "/issue", self._issue(" "))
        assert status == 400
        assert body == {"errorMessages": [], "errors": {"summary": "You must specify a summary of the issue."}}

    def test_an_unknown_issue_is_not_found(self, jira_api: RecordedJiraApi) -> None:
        assert self._call(jira_api, "GET", "/issue/HS-9")[0] == 404

    def test_a_search_is_paged_by_token(self, jira_api_with: Callable[..., RecordedJiraApi]) -> None:
        api = jira_api_with(page_size=2)
        for number in range(5):
            self._call(api, "POST", "/issue", self._issue(f"T{number}"))
        query = "/search/jql?jql=project+%3D+%22HS%22+ORDER+BY+key+ASC&maxResults=50"
        seen: List[str] = []
        token = ""
        while True:
            _, page, _ = self._call(api, "GET", query + (f"&nextPageToken={token}" if token else ""))
            seen.extend(str(self._at(issue, "key")) for issue in self._items(self._at(page, "issues")))
            if self._at(page, "isLast"):
                break
            token = str(self._at(page, "nextPageToken"))
        assert seen == ["HS-1", "HS-2", "HS-3", "HS-4", "HS-5"]

    def test_the_linear_workflow_refuses_a_transition_not_offered(
        self, jira_api_with: Callable[..., RecordedJiraApi]
    ) -> None:
        api = jira_api_with(workflow="linear")
        self._call(api, "POST", "/issue", self._issue())
        _, offered, _ = self._call(api, "GET", "/issue/HS-1/transitions")
        names = [self._at(item, "name") for item in self._items(self._at(offered, "transitions"))]
        assert names == ["Selected for development"]
        refused = self._call(api, "POST", "/issue/HS-1/transitions", {"transition": {"id": "16"}})
        assert refused[0] == 400
        assert refused[1] == {"errorMessages": ["Transition id '16' is not valid for this issue."], "errors": {}}
        assert self._call(api, "POST", "/issue/HS-1/transitions", {"transition": {"id": "12"}})[0] == 204

    def test_the_first_requests_are_rate_limited(self, jira_api_with: Callable[..., RecordedJiraApi]) -> None:
        api = jira_api_with(rate_limited=2)
        first = self._call(api, "GET", "/myself")
        assert first[0] == 429
        assert first[2]["Retry-After"] == "0"
        assert self._call(api, "GET", "/myself")[0] == 429
        assert self._call(api, "GET", "/myself")[0] == 200
        assert len(api.requests) == 3

    def test_a_blocks_link_appears_on_both_issues(self, jira_api: RecordedJiraApi) -> None:
        self._call(jira_api, "POST", "/issue", self._issue("A"))
        self._call(jira_api, "POST", "/issue", self._issue("B"))
        link: Dict[str, JsonValue] = {
            "type": {"name": "Blocks"},
            "inwardIssue": {"key": "HS-1"},
            "outwardIssue": {"key": "HS-2"},
        }
        assert self._call(jira_api, "POST", "/issueLink", link)[0] == 201
        blocker = jira_api.issues["HS-1"]
        blocked = jira_api.issues["HS-2"]
        assert self._at(blocker, "fields", "issuelinks", 0, "outwardIssue", "key") == "HS-2"
        assert self._at(blocked, "fields", "issuelinks", 0, "inwardIssue", "key") == "HS-1"
        assert self._at(blocked, "fields", "issuelinks", 0, "type", "inward") == "is blocked by"
        assert jira_api.links == [link]

    @pytest.mark.parametrize("initiative", [True, False])
    def test_the_initiative_type_follows_the_option(
        self, jira_api_with: Callable[..., RecordedJiraApi], initiative: bool
    ) -> None:
        api = jira_api_with(initiative=initiative)
        _, project, _ = self._call(api, "GET", "/project/HS")
        names = [self._at(entry, "name") for entry in self._items(self._at(project, "issueTypes"))]
        assert ("Initiative" in names) is initiative

    def test_a_refused_parent_is_answered_with_its_error(self, jira_api_with: Callable[..., RecordedJiraApi]) -> None:
        api = jira_api_with(refuse_parent=True)
        self._call(api, "POST", "/issue", self._issue("A"))
        status, body, _ = self._call(api, "PUT", "/issue/HS-1", {"fields": {"parent": {"key": "HS-1"}}})
        assert status == 400
        assert "parent" in self._object(self._at(body, "errors"))
