from __future__ import annotations

# Standard library imports
import asyncio
from datetime import UTC, datetime
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.credential.store import CredentialStore
from hscaffold.extension.adapter.git.bitbucket.bitbucket import BitbucketAdapter
from hscaffold.extension.adapter.git.bitbucket.client.client import BitbucketApi
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun
from tests.contract.git.host.bitbucket.fake.adapter.adapter import RecordedBitbucketHost
from tests.contract.git.host.bitbucket.fake.server.server import RecordedBitbucketServer


class TestBitbucketDegradation:
    CASES = [
        ("push_branch", lambda host, harness: asyncio.run(host.push_branch("feature"))),
        ("ensure_label", lambda host, harness: asyncio.run(host.ensure_label("automerge", "ffffff"))),
        ("label_pull_request", lambda host, harness: asyncio.run(host.label_pull_request(1, "automerge"))),
        ("enable_automerge", lambda host, harness: asyncio.run(host.enable_automerge(1))),
        ("milestones", lambda host, harness: asyncio.run(host.milestones())),
        ("close_milestone", lambda host, harness: asyncio.run(host.close_milestone("v1"))),
        ("create_issue", lambda host, harness: asyncio.run(host.create_issue("t", "b", []))),
        ("issue_form_files", lambda host, harness: host.issue_form_files()),
        ("start_workflow", lambda host, harness: asyncio.run(host.start_workflow("ci", "feature", {}))),
        ("follow_run", lambda host, harness: asyncio.run(host.follow_run(WorkflowRun(id="1", workflow="ci")))),
        ("create_release", lambda host, harness: asyncio.run(host.create_release("v1", "notes"))),
    ]

    def build(self, git_config: GitConfig, caller: GitCaller) -> BitbucketAdapter:
        api = BitbucketApi(repository="acme/demo", site="http://127.0.0.1:9", store=CredentialStore(environment={}))
        return BitbucketAdapter(git_config, caller, api=api)

    @pytest.mark.parametrize(("operation", "call"), CASES, ids=[case[0] for case in CASES])
    def test_an_operation_bitbucket_cannot_do_returns_a_degradation_naming_it(
        self,
        git_config: GitConfig,
        harness_config: HarnessConfig,
        operation: str,
        call: Callable[[BitbucketAdapter, HarnessConfig], Degradation],
    ) -> None:
        result = call(self.build(git_config, GitCaller.PERSON), harness_config)
        assert isinstance(result, Degradation)
        assert result.operation == operation

    @pytest.mark.parametrize(("operation", "call"), CASES, ids=[case[0] for case in CASES])
    def test_every_degradation_has_a_reason_an_alternative_and_is_not_off(
        self,
        git_config: GitConfig,
        harness_config: HarnessConfig,
        operation: str,
        call: Callable[[BitbucketAdapter, HarnessConfig], Degradation],
    ) -> None:
        result = call(self.build(git_config, GitCaller.PERSON), harness_config)
        assert isinstance(result, Degradation)
        assert result.reason.strip()
        assert result.instead.strip()
        assert result.off is False

    def test_automerge_names_the_mechanism_left(self, git_config: GitConfig) -> None:
        result = asyncio.run(self.build(git_config, GitCaller.PERSON).enable_automerge(1))
        assert isinstance(result, Degradation)
        assert "pipeline" in result.instead
        assert "person" in result.instead

    def test_a_label_degradation_says_pull_requests_have_no_label(self, git_config: GitConfig) -> None:
        result = asyncio.run(self.build(git_config, GitCaller.PERSON).label_pull_request(1, "automerge"))
        assert isinstance(result, Degradation)
        assert "label" in result.reason

    @pytest.mark.parametrize("operation", ["create_release", "start_workflow", "merge_pull_request"])
    def test_an_agent_still_gets_the_reserved_error_not_a_degradation(
        self, git_config: GitConfig, operation: str
    ) -> None:
        host = self.build(git_config, GitCaller.AGENT)
        calls = {
            "create_release": lambda: asyncio.run(host.create_release("v1", "notes")),
            "start_workflow": lambda: asyncio.run(host.start_workflow("ci", "feature", {})),
            "merge_pull_request": lambda: asyncio.run(host.merge_pull_request(1)),
        }
        with pytest.raises(SEGitHostReservedError):
            calls[operation]()

    def test_review_comments_are_a_capability_so_they_have_no_reason_to_degrade(self) -> None:
        assert GitHostCapability.REVIEW_COMMENTS in BitbucketAdapter.CAPABILITIES
        for operation in ("review_comments", "reply_to_comment"):
            assert operation not in BitbucketAdapter.REASONS
            assert operation not in BitbucketAdapter.INSTEAD

    def test_reading_and_answering_comments_no_longer_degrade(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("comment")
        host = RecordedBitbucketHost(git_config)
        comment = ReviewComment(
            id="102", author="ada", thread="101", posted_at=datetime(2025, 3, 1, 10, 30, tzinfo=UTC)
        )
        assert isinstance(asyncio.run(host.review_comments(1)), list)
        assert isinstance(asyncio.run(host.reply_to_comment(1, comment, "Fixed.")), ReviewComment)
