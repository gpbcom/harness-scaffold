from __future__ import annotations

# Standard library imports
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Callable, Sequence, Tuple, Union

# Third-party imports
import pytest
from pydantic import BaseModel

# First-party imports
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, PullRequestState
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun
from tests.contract.git.host.contract import GitHostContract


@pytest.mark.usefixtures("offline")
class TestPlainGitContract:
    contract = GitHostContract()

    def _hosting_calls(
        self, adapter: PlainGitAdapter
    ) -> Tuple[Tuple[str, str, Callable[[], Union[BaseModel, Sequence[BaseModel], Sequence[str], None]]], ...]:
        comment = ReviewComment(id="1", author="someone", thread="1", posted_at=datetime(2026, 1, 1, tzinfo=UTC))
        return (
            ("check_access", "accounts", lambda: adapter.check_access()),
            ("current_account", "accounts", lambda: adapter.current_account()),
            ("find_account", "accounts", lambda: adapter.find_account("someone")),
            ("approvals", "accounts", lambda: adapter.approvals(1)),
            ("review_comments", "review-comments", lambda: adapter.review_comments(1)),
            ("reply_to_comment", "review-comments", lambda: adapter.reply_to_comment(1, comment, "Done.")),
            ("enable_automerge", "automerge", lambda: adapter.enable_automerge(1)),
            ("read_branch_protection", "branch-protection", lambda: adapter.read_branch_protection("feature")),
            (
                "set_branch_protection",
                "branch-protection",
                lambda: adapter.set_branch_protection("feature", BranchProtection(branch="feature")),
            ),
            ("check_status", "check-status", lambda: adapter.check_status("feature")),
            ("issue_form_files", "issue-forms", lambda: adapter.issue_form_files()),
            ("create_issue", "issue-forms", lambda: adapter.create_issue("title", "body", [])),
            ("ensure_label", "labels", lambda: adapter.ensure_label("label", "ffffff")),
            ("label_pull_request", "labels", lambda: adapter.label_pull_request(1, "label")),
            ("find_pull_request", "pull-requests", lambda: adapter.find_pull_request("feature")),
            (
                "open_pull_request",
                "pull-requests",
                lambda: adapter.open_pull_request("feature", "develop", "title", "body"),
            ),
            ("get_pull_request", "pull-requests", lambda: adapter.get_pull_request(1)),
            ("list_pull_requests", "pull-requests", lambda: adapter.list_pull_requests(PullRequestState.OPEN)),
            ("merge_pull_request", "pull-requests", lambda: adapter.merge_pull_request(1)),
            ("start_workflow", "workflows", lambda: adapter.start_workflow("ci", "feature", {})),
            ("follow_run", "workflows", lambda: adapter.follow_run(WorkflowRun(id="1", workflow="ci"))),
            ("milestones", "milestones", lambda: adapter.milestones()),
            ("close_milestone", "milestones", lambda: adapter.close_milestone("v1")),
            ("create_release", "releases", lambda: adapter.create_release("v1", "notes")),
        )

    def test_every_operation_and_hook_is_present_callable_and_not_abstract(self) -> None:
        self.contract.check_operations(PlainGitAdapter)

    def test_the_interface_version_is_one_the_contract_accepts(
        self, make_adapter: Callable[..., PlainGitAdapter], clone: Path
    ) -> None:
        self.contract.check_interface_version(make_adapter(clone))

    def test_the_description_holds_the_identifier_and_no_capability(
        self, make_adapter: Callable[..., PlainGitAdapter], clone: Path
    ) -> None:
        adapter = make_adapter(clone)

        self.contract.check_description(adapter)

        assert adapter.describe().id == "plain"
        assert adapter.describe().capabilities == []

    def test_each_operation_of_a_missing_capability_degrades_naming_itself(
        self,
        make_adapter: Callable[..., PlainGitAdapter],
        clone: Path,
        plain_config: HarnessConfig,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.chdir(clone)

        self.contract.check_degradations(make_adapter(clone), plain_config)

    def test_an_agent_never_runs_a_reserved_operation_and_no_one_touches_a_long_lived_branch(
        self, clone: Path, plain_git_config: GitConfig, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.chdir(clone)

        self.contract.check_reserved(PlainGitAdapter, plain_git_config)

    def test_the_reserved_and_the_agent_operations_are_marked_apart(
        self, make_adapter: Callable[..., PlainGitAdapter], clone: Path
    ) -> None:
        self.contract.check_marked_apart(make_adapter(clone))

    def test_a_second_pull_request_for_the_same_branch_is_the_first_one(
        self, make_adapter: Callable[..., PlainGitAdapter], clone: Path
    ) -> None:
        self.contract.check_idempotent_pull_request(make_adapter(clone))

    def test_every_hosting_call_answers_off_with_its_feature_in_the_reason(
        self, make_adapter: Callable[..., PlainGitAdapter], clone: Path
    ) -> None:
        adapter = make_adapter(clone)

        for operation, feature, call in self._hosting_calls(adapter):
            answer = call()

            assert isinstance(answer, Degradation), operation
            assert answer.off is True, operation
            assert answer.operation == operation
            assert feature in answer.reason, operation

    def test_each_feature_is_logged_once_at_info_however_many_calls_are_made(
        self, make_adapter: Callable[..., PlainGitAdapter], clone: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        adapter = make_adapter(clone)
        caplog.set_level(logging.DEBUG)

        for _ in range(3):
            for _operation, _feature, call in self._hosting_calls(adapter):
                call()

        features = sorted({feature for _operation, feature, _call in self._hosting_calls(adapter)})
        info = [record.getMessage() for record in caplog.records if record.levelno == logging.INFO]
        for feature in features:
            assert len([message for message in info if feature in message]) == 1, feature
        assert [record for record in caplog.records if record.levelno >= logging.WARNING] == []

    def test_an_agent_is_refused_the_reserved_hosting_calls(
        self, make_adapter: Callable[..., PlainGitAdapter], clone: Path
    ) -> None:
        agent = make_adapter(clone, GitCaller.AGENT)

        assert isinstance(agent.check_access(), Degradation)
