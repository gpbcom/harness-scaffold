from __future__ import annotations

# Standard library imports
import asyncio
from typing import Callable, List, Tuple

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.model.extension.adapter.git.approval.approval import Approval
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import CheckState, GitCaller, PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab


class TestGitLabAdapterRequests:
    def test_a_merge_request_is_found_by_its_source_branch(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("request")

        found = asyncio.run(adapter(server).find_pull_request("feature-a"))

        assert isinstance(found, PullRequest)
        assert (found.number, found.head, found.base) == (7, "feature-a", "develop")

    def test_no_merge_request_for_a_branch_gives_none(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("request")

        assert asyncio.run(adapter(server).find_pull_request("feature-none")) is None

    def test_a_merge_request_is_opened_on_the_given_base(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        sent: Callable[[RecordedGitLab], List[JsonValue]],
    ) -> None:
        server = serve("request")

        opened = asyncio.run(adapter(server).open_pull_request("feature-b", "release/1", "Add b", "Body of b."))

        assert isinstance(opened, PullRequest)
        assert (opened.number, opened.base) == (8, "release/1")
        assert {
            "source_branch": "feature-b",
            "target_branch": "release/1",
            "title": "Add b",
            "description": "Body of b.",
        } in sent(server)

    def test_a_draft_merge_request_has_a_draft_title(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        sent: Callable[[RecordedGitLab], List[JsonValue]],
    ) -> None:
        server = serve("request")

        asyncio.run(adapter(server).open_pull_request("feature-b", "release/1", "Add b", "Body of b.", draft=True))

        assert {
            "source_branch": "feature-b",
            "target_branch": "release/1",
            "title": "Draft: Add b",
            "description": "Body of b.",
        } in sent(server)

    def test_a_merge_request_is_not_opened_twice(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        project: str,
    ) -> None:
        server = serve("request")

        opened = asyncio.run(adapter(server).open_pull_request("feature-a", "develop", "Add a", "Body of a."))

        assert isinstance(opened, PullRequest)
        assert opened.number == 7
        assert f"POST {project}/merge_requests" not in paths(server)

    def test_a_merge_request_comes_with_its_labels_checks_and_approvals(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("request")

        found = asyncio.run(adapter(server).get_pull_request(7))

        assert isinstance(found, PullRequest)
        assert found.labels == ["automerge", "size-s"]
        assert {check.name: check.state for check in found.checks} == {
            "lint": CheckState.SUCCESS,
            "test": CheckState.PENDING,
        }
        assert sorted(approval.account.login for approval in found.approvals) == ["alice", "bob"]

    def test_a_merge_request_without_a_pipeline_has_no_checks(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        project: str,
    ) -> None:
        server = serve("request")

        found = asyncio.run(adapter(server).get_pull_request(8))

        assert isinstance(found, PullRequest)
        assert found.checks == []
        assert not any("/pipelines/" in path for path in paths(server))

    def test_every_request_goes_to_the_project_with_the_token(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        project: str,
        token: str,
    ) -> None:
        server = serve("request")

        asyncio.run(adapter(server).get_pull_request(7))

        assert server.received
        assert all(f" {project}/" in entry for entry in server.received)
        assert server.tokens
        assert set(server.tokens) == {token}
        assert server.unmatched == []

    @pytest.mark.parametrize(
        ("state", "number"),
        [(PullRequestState.OPEN, 11), (PullRequestState.MERGED, 12), (PullRequestState.CLOSED, 13)],
    )
    def test_merge_requests_are_listed_by_state(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        state: PullRequestState,
        number: int,
    ) -> None:
        server = serve("request")

        listed = asyncio.run(adapter(server).list_pull_requests(state))

        assert isinstance(listed, list)
        assert [item.number for item in listed] == [number]
        assert [item.state for item in listed] == [state]

    def test_an_existing_label_is_not_created_again(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        project: str,
    ) -> None:
        server = serve("request")

        done = asyncio.run(adapter(server).ensure_label("automerge", "00ff00"))

        assert done is None
        assert paths(server) == [f"GET {project}/labels/automerge"]

    def test_a_missing_label_is_created_with_a_hash_colour(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        sent: Callable[[RecordedGitLab], List[JsonValue]],
        project: str,
    ) -> None:
        server = serve("request")

        done = asyncio.run(adapter(server).ensure_label("needs review", "ff0000"))

        assert done is None
        assert paths(server) == [f"GET {project}/labels/needs%20review", f"POST {project}/labels"]
        assert {"name": "needs review", "color": "#ff0000"} in sent(server)

    def test_a_label_is_added_to_a_merge_request(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        sent: Callable[[RecordedGitLab], List[JsonValue]],
        project: str,
    ) -> None:
        server = serve("request")

        done = asyncio.run(adapter(server).label_pull_request(7, "automerge"))

        assert done is None
        assert paths(server) == [f"PUT {project}/merge_requests/7"]
        assert {"add_labels": "automerge"} in sent(server)

    def test_automerge_merges_when_the_pipeline_succeeds(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        sent: Callable[[RecordedGitLab], List[JsonValue]],
        project: str,
    ) -> None:
        server = serve("request")

        done = asyncio.run(adapter(server).enable_automerge(6))

        assert done is None
        assert paths(server) == [f"PUT {project}/merge_requests/6/merge"]
        assert {"merge_when_pipeline_succeeds": True} in sent(server)

    def test_a_refused_automerge_is_a_degradation_to_merge_by_hand(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("request")

        done = asyncio.run(adapter(server).enable_automerge(9))

        assert isinstance(done, Degradation)
        assert done.operation == "enable_automerge"
        assert done.reason
        assert done.instead == "Merge the merge request by hand once its pipeline succeeds."

    def test_a_person_merges_a_merge_request(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        paths: Callable[[RecordedGitLab], List[str]],
        sent: Callable[[RecordedGitLab], List[JsonValue]],
        project: str,
    ) -> None:
        server = serve("request")

        merged = asyncio.run(adapter(server, GitCaller.PERSON).merge_pull_request(7))

        assert isinstance(merged, PullRequest)
        assert merged.state == PullRequestState.MERGED
        assert paths(server) == [f"PUT {project}/merge_requests/7/merge"]
        assert {} in sent(server)

    def test_the_approvals_are_the_approval_notes_of_the_merge_request(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
    ) -> None:
        server = serve("request")

        found = asyncio.run(adapter(server).approvals(7))

        assert isinstance(found, list)
        assert all(isinstance(approval, Approval) for approval in found)
        assert sorted(approval.account.login for approval in found) == ["alice", "bob"]

    @pytest.mark.parametrize(
        ("operation", "arguments"),
        [
            ("merge_pull_request", (1,)),
            ("set_branch_protection", ("feature-x", BranchProtection(branch="feature-x"))),
            ("start_workflow", ("release", "main", {})),
            ("create_release", ("v1.0.0", "Notes.")),
        ],
    )
    def test_an_agent_is_refused_each_reserved_operation_and_no_request_is_sent(
        self,
        serve: Callable[[str], RecordedGitLab],
        adapter: Callable[..., GitLabAdapter],
        operation: str,
        arguments: Tuple[JsonValue, ...],
    ) -> None:
        server = serve("request")

        with pytest.raises(SEGitHostReservedError):
            asyncio.run(getattr(adapter(server, GitCaller.AGENT), operation)(*arguments))

        assert server.received == []
