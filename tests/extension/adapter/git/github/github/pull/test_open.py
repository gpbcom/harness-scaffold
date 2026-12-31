from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, Dict, List

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.extension.adapter.git.enums import PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostNotFoundError, SEGitHostRefusedError
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from tests.extension.adapter.git.github.github.pull.conftest import HostFactory

REPO = "/api/v3/repos/octo/demo"
Exchange = Dict[str, JsonValue]


def posts(requests: List[Dict[str, JsonValue]], path: str) -> List[Dict[str, JsonValue]]:
    return [request for request in requests if request["method"] == "POST" and request["path"] == REPO + path]


class TestGitHubPullRequestOpening:
    def new_pull_exchanges(self, pull_json: Callable[..., Exchange], **kwargs: JsonValue) -> List[Exchange]:
        return [
            {"method": "GET", "path": f"{REPO}/pulls", "query": {"state": "open"}, "status": 200, "body": []},
            {"method": "POST", "path": f"{REPO}/pulls", "status": 201, "body": pull_json(**kwargs)},
        ]

    def test_the_base_given_is_sent_in_the_post_body(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        labelling: Callable[..., List[Exchange]],
        quiet_checks: Callable[..., List[Exchange]],
    ) -> None:
        exchanges = self.new_pull_exchanges(pull_json) + labelling() + quiet_checks()
        adapter, replay = host_for(exchanges)
        result = asyncio.run(adapter.open_pull_request("feature/x", "develop", "A title", "A body"))
        body = posts(replay.requests, "/pulls")[0]["body"]
        assert isinstance(result, PullRequest)
        assert body == {"head": "feature/x", "base": "develop", "title": "A title", "body": "A body", "draft": False}
        assert result.base == "develop"

    def test_the_new_pull_request_carries_the_automerge_label(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        labelling: Callable[..., List[Exchange]],
        quiet_checks: Callable[..., List[Exchange]],
    ) -> None:
        exchanges = self.new_pull_exchanges(pull_json) + labelling() + quiet_checks()
        adapter, replay = host_for(exchanges)
        result = asyncio.run(adapter.open_pull_request("feature/x", "develop", "A title", "A body"))
        assert isinstance(result, PullRequest)
        assert "automerge" in result.labels
        assert posts(replay.requests, "/issues/7/labels")[0]["body"] == {"labels": ["automerge"]}

    def test_a_missing_automerge_label_is_created(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        labelling: Callable[..., List[Exchange]],
        quiet_checks: Callable[..., List[Exchange]],
    ) -> None:
        missing: List[Exchange] = [
            {"method": "GET", "path": f"{REPO}/labels/automerge", "status": 404, "body": {"message": "Not Found"}},
            {"method": "POST", "path": f"{REPO}/labels", "status": 201, "body": {"name": "automerge"}},
        ]
        exchanges = self.new_pull_exchanges(pull_json) + missing + labelling() + quiet_checks()
        adapter, replay = host_for(exchanges)
        asyncio.run(adapter.open_pull_request("feature/x", "develop", "A title", "A body"))
        assert posts(replay.requests, "/labels")[0]["body"] == {"name": "automerge", "color": "0e8a16"}

    def test_the_configured_automerge_label_is_used(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        labelling: Callable[..., List[Exchange]],
        quiet_checks: Callable[..., List[Exchange]],
    ) -> None:
        exchanges = self.new_pull_exchanges(pull_json) + labelling(label="ship-it") + quiet_checks()
        adapter, replay = host_for(exchanges, label="ship-it")
        result = asyncio.run(adapter.open_pull_request("feature/x", "develop", "A title", "A body"))
        assert isinstance(result, PullRequest)
        assert "ship-it" in result.labels
        assert posts(replay.requests, "/issues/7/labels")[0]["body"] == {"labels": ["ship-it"]}

    def test_a_second_call_for_the_same_branch_makes_no_second_post(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        labelling: Callable[..., List[Exchange]],
        quiet_checks: Callable[..., List[Exchange]],
    ) -> None:
        open_again: List[Exchange] = [
            {
                "method": "GET",
                "path": f"{REPO}/pulls",
                "query": {"state": "open"},
                "status": 200,
                "body": [pull_json(labels=("automerge",))],
                "repeat": True,
            }
        ]
        exchanges = self.new_pull_exchanges(pull_json) + open_again + labelling() + quiet_checks()
        adapter, replay = host_for(exchanges)
        first = asyncio.run(adapter.open_pull_request("feature/x", "develop", "A title", "A body"))
        second = asyncio.run(adapter.open_pull_request("feature/x", "develop", "A title", "A body"))
        assert isinstance(first, PullRequest)
        assert isinstance(second, PullRequest)
        assert len(posts(replay.requests, "/pulls")) == 1
        assert second.number == first.number

    def test_the_search_for_an_open_pull_request_names_the_head_branch(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        labelling: Callable[..., List[Exchange]],
        quiet_checks: Callable[..., List[Exchange]],
    ) -> None:
        exchanges = self.new_pull_exchanges(pull_json) + labelling() + quiet_checks()
        adapter, replay = host_for(exchanges)
        asyncio.run(adapter.open_pull_request("feature/x", "develop", "A title", "A body"))
        search = next(r for r in replay.requests if r["method"] == "GET" and r["path"] == f"{REPO}/pulls")
        assert search["query"] == {"state": "open", "head": "octo:feature/x"}

    def test_an_open_pull_request_without_the_label_gets_it(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        labelling: Callable[..., List[Exchange]],
        quiet_checks: Callable[..., List[Exchange]],
    ) -> None:
        existing: List[Exchange] = [
            {"method": "GET", "path": f"{REPO}/pulls", "query": {"state": "open"}, "status": 200, "body": [pull_json()]}
        ]
        adapter, replay = host_for(existing + labelling() + quiet_checks())
        result = asyncio.run(adapter.open_pull_request("feature/x", "develop", "A title", "A body"))
        assert isinstance(result, PullRequest)
        assert posts(replay.requests, "/pulls") == []
        assert posts(replay.requests, "/issues/7/labels")[0]["body"] == {"labels": ["automerge"]}

    def test_a_draft_gets_no_automerge_label(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        labelling: Callable[..., List[Exchange]],
        quiet_checks: Callable[..., List[Exchange]],
    ) -> None:
        exchanges = self.new_pull_exchanges(pull_json, draft=True) + labelling() + quiet_checks()
        adapter, replay = host_for(exchanges)
        result = asyncio.run(adapter.open_pull_request("feature/x", "develop", "A title", "A body", draft=True))
        assert isinstance(result, PullRequest)
        assert result.draft is True
        assert "automerge" not in result.labels
        body = posts(replay.requests, "/pulls")[0]["body"]
        assert isinstance(body, dict)
        assert body["draft"] is True
        assert posts(replay.requests, "/issues/7/labels") == []

    def test_a_refusal_quotes_the_reason_of_github(self, host_for: HostFactory) -> None:
        refusal: Exchange = {
            "message": "Validation Failed",
            "errors": [{"message": "No commits between develop and feature/x"}],
        }
        exchanges: List[Exchange] = [
            {"method": "GET", "path": f"{REPO}/pulls", "query": {"state": "open"}, "status": 200, "body": []},
            {"method": "POST", "path": f"{REPO}/pulls", "status": 422, "body": refusal},
        ]
        adapter, _ = host_for(exchanges)
        with pytest.raises(SEGitHostRefusedError, match="Validation Failed") as raised:
            asyncio.run(adapter.open_pull_request("feature/x", "develop", "A title", "A body"))
        assert raised.value.adapter_id == "github"

    @pytest.mark.parametrize(
        ("kwargs", "state"),
        [
            ({}, PullRequestState.OPEN),
            ({"state": "closed"}, PullRequestState.CLOSED),
            ({"state": "closed", "merged": True}, PullRequestState.MERGED),
        ],
    )
    def test_a_pull_request_is_read_in_each_of_its_states(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        quiet_checks: Callable[..., List[Exchange]],
        kwargs: Dict[str, JsonValue],
        state: PullRequestState,
    ) -> None:
        read: List[Exchange] = [
            {"method": "GET", "path": f"{REPO}/pulls/7", "status": 200, "body": pull_json(**kwargs)}
        ]
        adapter, _ = host_for(read + quiet_checks())
        result = asyncio.run(adapter.get_pull_request(7))
        assert isinstance(result, PullRequest)
        assert (result.number, result.head, result.base, result.state) == (7, "feature/x", "develop", state)

    def test_a_missing_pull_request_is_not_found(self, host_for: HostFactory) -> None:
        missing: List[Exchange] = [
            {"method": "GET", "path": f"{REPO}/pulls/99", "status": 404, "body": {"message": "Not Found"}}
        ]
        adapter, _ = host_for(missing)
        with pytest.raises(SEGitHostNotFoundError):
            asyncio.run(adapter.get_pull_request(99))

    @pytest.mark.parametrize(
        ("state", "query", "numbers"),
        [
            (PullRequestState.OPEN, "open", [3]),
            (PullRequestState.CLOSED, "closed", [1]),
            (PullRequestState.MERGED, "closed", [2]),
        ],
    )
    def test_pull_requests_are_listed_by_state(
        self,
        host_for: HostFactory,
        pull_json: Callable[..., Exchange],
        quiet_checks: Callable[..., List[Exchange]],
        state: PullRequestState,
        query: str,
        numbers: List[int],
    ) -> None:
        listing: List[Exchange] = [
            {
                "method": "GET",
                "path": f"{REPO}/pulls",
                "query": {"state": "open"},
                "status": 200,
                "body": [pull_json(number=3, head="feature/c")],
                "repeat": True,
            },
            {
                "method": "GET",
                "path": f"{REPO}/pulls",
                "query": {"state": "closed"},
                "status": 200,
                "body": [
                    pull_json(number=1, head="feature/a", state="closed"),
                    pull_json(number=2, head="feature/b", state="closed", merged=True),
                ],
                "repeat": True,
            },
        ]
        adapter, replay = host_for(listing + quiet_checks(numbers=(1, 2, 3)))
        result = asyncio.run(adapter.list_pull_requests(state))
        assert isinstance(result, list)
        assert [pull.number for pull in result] == numbers
        assert all(pull.state == state for pull in result)
        query_sent = replay.requests[0]["query"]
        assert isinstance(query_sent, dict)
        assert query_sent["state"] == query
