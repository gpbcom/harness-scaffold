from __future__ import annotations

# Standard library imports
import asyncio
from datetime import UTC, datetime
from typing import Callable, ClassVar, Dict, List, Optional, Union

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import CheckState, GitCaller, PullRequestState, ReviewState
from hscaffold.model.extension.adapter.git.exception import SEGitHostRefusedError
from hscaffold.model.extension.adapter.git.pull.request.request import PullRequest
from tests.contract.git.host.bitbucket.fake.adapter.adapter import RecordedBitbucketHost
from tests.contract.git.host.bitbucket.fake.server.server import RecordedBitbucketServer


class TestBitbucketPullRequest:
    PULLS: ClassVar[str] = "/repositories/acme/demo/pullrequests"
    OPEN_QUERY: ClassVar[str] = 'source.branch.name="feature/x" AND state="OPEN"'

    def _posts(
        self, server: RecordedBitbucketServer, path: str = "/repositories/acme/demo/pullrequests"
    ) -> List[Dict[str, JsonValue]]:
        return [call for call in server.received if call["method"] == "POST" and call["path"] == path]

    def _query_value(self, call: Dict[str, JsonValue], name: str) -> JsonValue:
        query = call["query"]
        assert isinstance(query, dict)
        value = query[name]
        return value[0] if isinstance(value, list) else value

    def _pull(self, value: Union[PullRequest, Degradation]) -> PullRequest:
        assert isinstance(value, PullRequest)
        return value

    def test_opening_a_pull_request_posts_the_branch_the_base_the_title_the_body_and_the_draft_flag(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        server = serve("pull-request")
        host = RecordedBitbucketHost(git_config)
        opened = self._pull(asyncio.run(host.open_pull_request("feature/x", "develop", "Title", "Body")))
        posts = self._posts(server)
        assert len(posts) == 1
        body = posts[0]["body"]
        assert isinstance(body, dict)
        assert body["source"] == {"branch": {"name": "feature/x"}}
        assert body["destination"] == {"branch": {"name": "develop"}}
        assert body["title"] == "Title"
        assert body["description"] == "Body"
        assert body["draft"] is False
        assert opened.number == 1

    def test_a_second_pull_request_for_the_same_branch_is_the_first_one_and_posts_nothing(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        server = serve("pull-request")
        host = RecordedBitbucketHost(git_config)
        first = self._pull(asyncio.run(host.open_pull_request("feature/x", "develop", "Title", "Body")))
        second = self._pull(asyncio.run(host.open_pull_request("feature/x", "develop", "Title", "Body")))
        assert second.number == first.number
        assert len(self._posts(server)) == 1

    def test_no_pull_request_is_found_when_none_is_open_and_the_query_names_the_branch_and_the_state(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        server = serve("pull-request")
        host = RecordedBitbucketHost(git_config)
        assert asyncio.run(host.find_pull_request("feature/x")) is None
        assert len(server.received) == 1
        assert server.received[0]["method"] == "GET"
        assert server.received[0]["path"] == self.PULLS
        assert self._query_value(server.received[0], "q") == self.OPEN_QUERY

    def test_a_pull_request_is_read_with_its_approvals_and_its_checks(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        server = serve("pull-request")
        host = RecordedBitbucketHost(git_config)
        pull = self._pull(asyncio.run(host.get_pull_request(1)))
        assert pull.number == 1
        assert pull.address == "https://bitbucket.org/acme/demo/pull-requests/1"
        assert pull.head == "feature/x"
        assert pull.base == "develop"
        assert pull.state == PullRequestState.OPEN
        assert pull.draft is True
        assert pull.labels == []
        assert [approval.account.login for approval in pull.approvals] == ["ada"]
        assert [(check.name, check.state) for check in pull.checks] == [
            ("Build", CheckState.SUCCESS),
            ("lint", CheckState.PENDING),
        ]
        assert pull.checks[0].address == "https://bitbucket.org/acme/demo/pipelines/results/2"
        assert any(call["path"] == f"{self.PULLS}/1/statuses" for call in server.received)

    def test_closed_pull_requests_ask_for_declined_and_a_superseded_one_is_closed(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        server = serve("pull-request")
        host = RecordedBitbucketHost(git_config)
        pulls = asyncio.run(host.list_pull_requests(PullRequestState.CLOSED))
        assert isinstance(pulls, list)
        assert self._query_value(server.received[0], "state") == "DECLINED"
        assert [pull.number for pull in pulls] == [2, 3]
        assert {pull.state for pull in pulls} == {PullRequestState.CLOSED}

    def test_approvals_give_each_approved_participant_with_the_time_it_took_place(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("pull-request")
        host = RecordedBitbucketHost(git_config)
        approvals = asyncio.run(host.approvals(1))
        assert isinstance(approvals, list)
        assert [approval.account.login for approval in approvals] == ["ada"]
        assert approvals[0].approved_at == datetime(2025, 3, 2, 10, 15, tzinfo=UTC)

    def test_a_person_merges_a_pull_request_and_gets_it_back_merged(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        server = serve("pull-request")
        host = RecordedBitbucketHost(git_config, GitCaller.PERSON)
        merged = self._pull(asyncio.run(host.merge_pull_request(1)))
        assert merged.number == 1
        assert merged.state == PullRequestState.MERGED
        assert len(self._posts(server, f"{self.PULLS}/1/merge")) == 1

    def test_a_refused_pull_request_raises_an_error_that_quotes_the_host(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("pull-request")
        host = RecordedBitbucketHost(git_config)
        asyncio.run(host.open_pull_request("feature/x", "develop", "Title", "Body"))
        with pytest.raises(SEGitHostRefusedError) as raised:
            asyncio.run(host.open_pull_request("feature/y", "develop", "Title", "Body"))
        assert "source branch feature/y does not exist" in raised.value.cause

    @pytest.mark.parametrize(
        ("number", "review_state"),
        [
            (1, ReviewState.APPROVED),
            (4, ReviewState.CHANGES_REQUESTED),
            (5, ReviewState.NONE),
            (6, ReviewState.APPROVED),
            (7, ReviewState.APPROVED),
        ],
        ids=["approved", "changes-requested-wins", "none", "approved-flag-alone", "approved-state-alone"],
    )
    def test_the_review_state_of_a_pull_request_comes_from_its_participants(
        self,
        serve: Callable[[str], RecordedBitbucketServer],
        git_config: GitConfig,
        number: int,
        review_state: ReviewState,
    ) -> None:
        serve("pull-request")
        pull = self._pull(asyncio.run(RecordedBitbucketHost(git_config).get_pull_request(number)))
        assert pull.review_state == review_state

    @pytest.mark.parametrize(("number", "commit"), [(1, "a" * 40), (5, None)], ids=["given", "missing"])
    def test_the_head_commit_of_a_pull_request_is_the_commit_of_its_source(
        self,
        serve: Callable[[str], RecordedBitbucketServer],
        git_config: GitConfig,
        number: int,
        commit: Optional[str],
    ) -> None:
        serve("pull-request")
        pull = self._pull(asyncio.run(RecordedBitbucketHost(git_config).get_pull_request(number)))
        assert pull.head_commit == commit

    def test_a_listed_pull_request_has_its_head_commit_too(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("pull-request")
        pulls = asyncio.run(RecordedBitbucketHost(git_config).list_pull_requests(PullRequestState.CLOSED))
        assert isinstance(pulls, list)
        assert [pull.head_commit for pull in pulls] == ["b" * 40, "c" * 40]

    def test_bitbucket_says_nothing_about_merging_so_mergeable_is_unknown(
        self, serve: Callable[[str], RecordedBitbucketServer], git_config: GitConfig
    ) -> None:
        serve("pull-request")
        pull = self._pull(asyncio.run(RecordedBitbucketHost(git_config).get_pull_request(1)))
        assert pull.mergeable is None
