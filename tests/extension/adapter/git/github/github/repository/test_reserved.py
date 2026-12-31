from __future__ import annotations

# Standard library imports
import asyncio
import logging
from typing import Callable, ClassVar, Dict, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from tests.contract.git.host.github.replay.server import GitHubReplay


class TestGitHubReservedOperations:
    PULL: ClassVar[Dict[str, JsonValue]] = {
        "number": 5,
        "html_url": "http://example.test/octo/demo/pull/5",
        "state": "closed",
        "merged_at": "2026-01-01T00:00:00Z",
        "draft": False,
        "head": {"ref": "feature-x", "sha": "a" * 40},
        "base": {"ref": "develop"},
        "labels": [],
        "node_id": "PR_5",
    }

    @pytest.mark.parametrize(
        ("operation", "arguments"),
        [
            ("merge_pull_request", (5,)),
            ("set_branch_protection", ("feature-x", BranchProtection(branch="feature-x"))),
            ("start_workflow", ("ci.yml", "feature-x", {})),
            ("create_release", ("v1.0.0", "Notes.")),
        ],
    )
    def test_an_agent_is_refused_a_reserved_operation_before_any_request(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        adapter: Callable[..., GitHubAdapter],
        caplog: pytest.LogCaptureFixture,
        operation: str,
        arguments: Tuple[JsonValue, ...],
    ) -> None:
        server = replay([])
        host = adapter(server.site)

        with caplog.at_level(logging.DEBUG), pytest.raises(SEGitHostReservedError) as caught:
            asyncio.run(getattr(host, operation)(*arguments))

        assert caught.value.adapter_id == "github"
        assert caught.value.operation == operation
        assert operation in str(caught.value)
        assert any(record.levelno == logging.ERROR for record in caplog.records)
        assert server.requests == []

    def test_a_person_merge_reaches_the_host(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        exchange: Callable[..., Dict[str, JsonValue]],
        adapter: Callable[..., GitHubAdapter],
        calls: Callable[[GitHubReplay], List[str]],
    ) -> None:
        sha = "a" * 40
        server = replay(
            [
                exchange("PUT", "/repos/octo/demo/pulls/5/merge", body={"merged": True}),
                exchange("GET", "/repos/octo/demo/pulls/5", body=self.PULL),
                exchange(
                    "GET", f"/repos/octo/demo/commits/{sha}/check-runs", body={"total_count": 0, "check_runs": []}
                ),
                exchange("GET", f"/repos/octo/demo/commits/{sha}/status", body={"state": "success", "statuses": []}),
                exchange("GET", "/repos/octo/demo/pulls/5/reviews", body=[]),
            ]
        )

        merged = asyncio.run(adapter(server.site, GitCaller.PERSON).merge_pull_request(5))

        assert isinstance(merged, PullRequest)
        assert merged.number == 5
        assert calls(server)[0] == "PUT /repos/octo/demo/pulls/5/merge"
        assert server.unmatched == []

    @pytest.mark.parametrize("caller", [GitCaller.AGENT, GitCaller.PERSON])
    @pytest.mark.parametrize("branch", ["main", "develop"])
    @pytest.mark.parametrize("operation", ["push_branch", "delete_branch"])
    def test_nobody_pushes_to_or_deletes_a_long_lived_branch(
        self,
        replay: Callable[[List[Dict[str, JsonValue]]], GitHubReplay],
        adapter: Callable[..., GitHubAdapter],
        caplog: pytest.LogCaptureFixture,
        caller: GitCaller,
        branch: str,
        operation: str,
    ) -> None:
        server = replay([])
        host = adapter(server.site, caller)

        with caplog.at_level(logging.DEBUG), pytest.raises(SEGitHostReservedError) as caught:
            asyncio.run(getattr(host, operation)(branch))

        assert caught.value.adapter_id == "github"
        assert caught.value.operation == operation
        assert any(record.levelno == logging.ERROR for record in caplog.records)
        assert server.requests == []
