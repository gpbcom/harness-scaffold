from __future__ import annotations

# Standard library imports
import asyncio
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Callable, Coroutine, Dict, List, Optional, Sequence, Union

# Third-party imports
import pytest
from pydantic import BaseModel

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.git.plain.plain import PlainGitAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, PullRequestState
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from hscaffold.model.extension.adapter.git.protection.protection import BranchProtection
from hscaffold.model.extension.adapter.git.review.comment.comment import ReviewComment
from hscaffold.model.extension.adapter.git.run.workflow.run import WorkflowRun

LOGGER = "hscaffold.extension.adapter.git.plain.plain"

Call = Callable[
    [PlainGitAdapter, HarnessConfig],
    Coroutine[None, None, Optional[Union[BaseModel, Sequence[BaseModel], Sequence[str], bool]]],
]

HOSTING_CALLS: Dict[str, Call] = {
    "check_access": lambda adapter, harness: adapter.check_access(),
    "current_account": lambda adapter, harness: adapter.current_account(),
    "find_account": lambda adapter, harness: adapter.find_account("someone"),
    "get_pull_request": lambda adapter, harness: adapter.get_pull_request(1),
    "list_pull_requests": lambda adapter, harness: adapter.list_pull_requests(PullRequestState.OPEN),
    "find_pull_request": lambda adapter, harness: adapter.find_pull_request("feature/x"),
    "open_pull_request": lambda adapter, harness: adapter.open_pull_request("feature/x", "develop", "Title", "Body"),
    "ensure_label": lambda adapter, harness: adapter.ensure_label("automerge", "00ff00"),
    "label_pull_request": lambda adapter, harness: adapter.label_pull_request(1, "automerge"),
    "enable_automerge": lambda adapter, harness: adapter.enable_automerge(1),
    "merge_pull_request": lambda adapter, harness: adapter.merge_pull_request(1),
    "check_status": lambda adapter, harness: adapter.check_status("develop"),
    "read_branch_protection": lambda adapter, harness: adapter.read_branch_protection("main"),
    "set_branch_protection": lambda adapter, harness: adapter.set_branch_protection(
        "main", BranchProtection(branch="main")
    ),
    "approvals": lambda adapter, harness: adapter.approvals(1),
    "review_comments": lambda adapter, harness: adapter.review_comments(1),
    "reply_to_comment": lambda adapter, harness: adapter.reply_to_comment(
        1,
        ReviewComment(id="1", author="someone", thread="1", posted_at=datetime(2026, 1, 1, tzinfo=UTC)),
        "Done.",
    ),
    "milestones": lambda adapter, harness: adapter.milestones(),
    "close_milestone": lambda adapter, harness: adapter.close_milestone("v1"),
    "create_issue": lambda adapter, harness: adapter.create_issue("Title", "Body", ["bug"]),
    "issue_form_files": lambda adapter, harness: asyncio.sleep(0, result=adapter.issue_form_files()),
    "pipeline_files": lambda adapter, harness: asyncio.sleep(0, result=adapter.pipeline_files(harness)),
    "start_workflow": lambda adapter, harness: adapter.start_workflow("ci", "develop", {}),
    "follow_run": lambda adapter, harness: adapter.follow_run(WorkflowRun(id="1", workflow="ci")),
    "create_release": lambda adapter, harness: adapter.create_release("v1.0.0", "Notes"),
}

FEATURE_OF: Dict[str, str] = {
    "check_access": "accounts",
    "merge_pull_request": "pull-requests",
    "milestones": "milestones",
    "close_milestone": "milestones",
    "create_release": "releases",
    "current_account": "accounts",
    "enable_automerge": "automerge",
    "ensure_label": "labels",
    "check_status": "check-status",
    "read_branch_protection": "branch-protection",
    "set_branch_protection": "branch-protection",
    "start_workflow": "workflows",
    "follow_run": "workflows",
    "pipeline_files": "pipeline",
    "issue_form_files": "issue-forms",
    "create_issue": "issue-forms",
    "open_pull_request": "pull-requests",
    "approvals": "accounts",
    "review_comments": "review-comments",
    "reply_to_comment": "review-comments",
}


class TestPlainGitAdapter:
    @pytest.fixture
    def adapter(self, tmp_path: Path) -> PlainGitAdapter:
        return PlainGitAdapter(GitConfig.model_validate({"host": "plain"}), GitCaller.PERSON, root=tmp_path)

    def test_it_describes_itself_as_plain_with_no_capability(self, adapter: PlainGitAdapter) -> None:
        description = adapter.describe()
        assert description.id == "plain"
        assert description.interface_version == "2"
        assert description.capabilities == []

    def test_it_is_a_git_host_adapter(self, adapter: PlainGitAdapter) -> None:
        assert isinstance(adapter, GitHostAdapter)

    def test_the_root_defaults_to_the_current_folder(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.chdir(tmp_path)
        adapter = PlainGitAdapter(GitConfig.model_validate({"host": "plain"}))
        assert adapter.root == Path.cwd()

    def test_building_the_adapter_runs_no_git(self, tmp_path: Path) -> None:
        adapter = PlainGitAdapter(
            GitConfig.model_validate({"host": "plain"}), root=tmp_path / "missing", executable="no-such-git"
        )
        assert adapter.reported_features == set()

    @pytest.mark.parametrize("operation", sorted(HOSTING_CALLS))
    def test_every_hosting_call_returns_an_off_degradation(
        self, adapter: PlainGitAdapter, harness_config: HarnessConfig, operation: str
    ) -> None:
        answer = asyncio.run(HOSTING_CALLS[operation](adapter, harness_config))
        assert isinstance(answer, Degradation)
        assert answer.off is True
        assert answer.operation == operation
        assert adapter.feature(operation) in answer.reason

    @pytest.mark.parametrize("operation", sorted(HOSTING_CALLS))
    def test_the_reason_holds_the_feature_name(
        self, adapter: PlainGitAdapter, harness_config: HarnessConfig, operation: str
    ) -> None:
        answer = asyncio.run(HOSTING_CALLS[operation](adapter, harness_config))
        assert isinstance(answer, Degradation)
        expected = adapter.feature(operation)
        capability = [
            capability.value
            for capability, operations in GitHostAdapter.CAPABILITY_OPERATIONS.items()
            if operation in operations
        ]
        assert expected == (capability[0] if capability else PlainGitAdapter.FEATURES.get(operation, operation))
        assert expected in answer.reason

    @pytest.mark.parametrize(("operation", "feature"), sorted(FEATURE_OF.items()))
    def test_feature_maps_each_operation_as_pinned(
        self, adapter: PlainGitAdapter, operation: str, feature: str
    ) -> None:
        assert adapter.feature(operation) == feature

    def test_feature_maps_an_unknown_name_to_itself(self, adapter: PlainGitAdapter) -> None:
        assert adapter.feature("teleport") == "teleport"

    def test_a_feature_is_reported_once_per_run(
        self, adapter: PlainGitAdapter, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.DEBUG, logger=LOGGER):
            for _ in range(3):
                asyncio.run(adapter.enable_automerge(1))
            for _ in range(2):
                asyncio.run(adapter.label_pull_request(1, "automerge"))
        records = [record for record in caplog.records if record.name == LOGGER]
        infos = [record for record in records if record.levelno == logging.INFO]
        assert len(infos) == 2
        assert sum("automerge" in record.getMessage() for record in infos) == 1
        assert sum("labels" in record.getMessage() for record in infos) == 1
        assert len([record for record in records if record.levelno == logging.DEBUG]) == 3
        assert not [record for record in caplog.records if record.levelno >= logging.WARNING]

    def test_reported_features_holds_the_features_met(self, adapter: PlainGitAdapter) -> None:
        asyncio.run(adapter.enable_automerge(1))
        asyncio.run(adapter.label_pull_request(1, "automerge"))
        asyncio.run(adapter.milestones())
        assert adapter.reported_features == {"automerge", "labels", "milestones"}

    @pytest.mark.parametrize("operation", ["open_pull_request", "find_pull_request"])
    def test_pull_request_calls_give_the_merge_instructions_as_instead(
        self, adapter: PlainGitAdapter, harness_config: HarnessConfig, operation: str
    ) -> None:
        answer = asyncio.run(HOSTING_CALLS[operation](adapter, harness_config))
        assert isinstance(answer, Degradation)
        assert answer.instead == adapter.merge_instructions("feature/x")

    def test_the_merge_instructions_name_the_steps(self, adapter: PlainGitAdapter) -> None:
        text = adapter.merge_instructions("feature/x")
        assert "no pull request" in text
        assert "git switch develop" in text
        assert "git merge --no-ff feature/x" in text

    def test_the_merge_instructions_follow_the_development_branch(self, tmp_path: Path) -> None:
        config = GitConfig.model_validate({"host": "plain", "development-branch": "next"})
        text = PlainGitAdapter(config, root=tmp_path).merge_instructions("feature/x")
        assert "git switch next" in text
        assert "git merge --no-ff feature/x" in text

    @pytest.mark.parametrize("operation", ["pipeline_files", "issue_form_files"])
    def test_file_operations_give_no_file_only_an_off_degradation(
        self, adapter: PlainGitAdapter, harness_config: HarnessConfig, operation: str
    ) -> None:
        answer = asyncio.run(HOSTING_CALLS[operation](adapter, harness_config))
        assert not isinstance(answer, List)
        assert isinstance(answer, Degradation)
        assert answer.off is True

    @pytest.mark.parametrize("operation", GitHostAdapter.RESERVED_OPERATIONS)
    def test_an_agent_calling_a_reserved_operation_is_refused(
        self, tmp_path: Path, harness_config: HarnessConfig, operation: str
    ) -> None:
        adapter = PlainGitAdapter(GitConfig.model_validate({"host": "plain"}), GitCaller.AGENT, root=tmp_path)
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(HOSTING_CALLS[operation](adapter, harness_config))

    @pytest.mark.parametrize("branch", ["main", "develop"])
    @pytest.mark.parametrize("method", ["push_branch", "delete_branch"])
    def test_a_long_lived_branch_is_refused_before_any_git_runs(self, tmp_path: Path, method: str, branch: str) -> None:
        adapter = PlainGitAdapter(
            GitConfig.model_validate({"host": "plain"}), root=tmp_path / "missing", executable="no-such-git"
        )
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(getattr(adapter, method)(branch))
