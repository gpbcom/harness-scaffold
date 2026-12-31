from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import ClassVar, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.git.enums import GitHost
from hscaffold.model.extension.adapter.git.degradation.degradation import Degradation
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability
from hscaffold.model.extension.adapter.git.exception import SEGitHostReservedError
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.git.host.fake.host import FakeGitHost
from tests.contract.git.host.fake.limited_git_host import LimitedGitHost


class TestGitHostAdapter:
    RESERVED: ClassVar[List[str]] = ["merge_pull_request", "set_branch_protection", "start_workflow", "create_release"]

    def test_the_operations_are_the_29_pinned_names_in_order(self) -> None:
        assert GitHostAdapter.OPERATIONS == (
            "describe",
            "check_access",
            "current_account",
            "find_account",
            "push_branch",
            "list_branches",
            "delete_branch",
            "find_pull_request",
            "open_pull_request",
            "get_pull_request",
            "list_pull_requests",
            "ensure_label",
            "label_pull_request",
            "enable_automerge",
            "merge_pull_request",
            "check_status",
            "read_branch_protection",
            "set_branch_protection",
            "approvals",
            "review_comments",
            "reply_to_comment",
            "milestones",
            "close_milestone",
            "create_issue",
            "issue_form_files",
            "pipeline_files",
            "start_workflow",
            "follow_run",
            "create_release",
        )
        assert len(set(GitHostAdapter.OPERATIONS)) == 29

    @pytest.mark.parametrize(
        "operation",
        [
            "push_branch",
            "open_pull_request",
            "ensure_label",
            "enable_automerge",
            "check_status",
            "read_branch_protection",
            "set_branch_protection",
            "issue_form_files",
        ],
    )
    def test_the_operations_cover_branches_pull_requests_labels_automerge_ci_protection_and_forms(
        self, operation: str
    ) -> None:
        assert operation in GitHostAdapter.OPERATIONS

    def test_a_new_optional_operation_keeps_the_interface_version(self) -> None:
        assert GitHostAdapter.INTERFACE_VERSION == "2"
        assert GitHostAdapter.CONTRACT.interface_versions == ["2"]

    def test_the_review_comments_capability_stands_for_reading_and_answering(self) -> None:
        operations = GitHostAdapter.CAPABILITY_OPERATIONS[GitHostCapability.REVIEW_COMMENTS]

        assert operations == ("review_comments", "reply_to_comment")

    @pytest.mark.parametrize("operation", ["review_comments", "reply_to_comment"])
    def test_an_agent_may_read_and_answer_review_comments(self, operation: str, git_config: GitConfig) -> None:
        adapter = FakeGitHost(git_config, GitCaller.AGENT)

        assert operation not in GitHostAdapter.RESERVED_OPERATIONS
        assert operation in adapter.agent_operations()
        adapter.check_caller(operation)

    def test_the_reserved_and_long_lived_operations_are_the_pinned_ones(self) -> None:
        assert tuple(self.RESERVED) == GitHostAdapter.RESERVED_OPERATIONS
        assert GitHostAdapter.LONG_LIVED_OPERATIONS == ("push_branch", "delete_branch")

    def test_reserved_and_agent_operations_split_the_operations_with_no_overlap(self, git_config: GitConfig) -> None:
        adapter = FakeGitHost(git_config)

        reserved = adapter.reserved_operations()
        agent = adapter.agent_operations()

        assert reserved == self.RESERVED
        assert not set(reserved) & set(agent)
        assert sorted(reserved + agent) == sorted(GitHostAdapter.OPERATIONS)
        assert agent == [name for name in GitHostAdapter.OPERATIONS if name not in self.RESERVED]

    def test_reserved_operations_returns_a_new_list_each_time(self, git_config: GitConfig) -> None:
        adapter = FakeGitHost(git_config)

        adapter.reserved_operations().append("other")

        assert adapter.reserved_operations() == self.RESERVED

    def test_every_capability_is_a_key_and_every_listed_operation_is_an_operation(self) -> None:
        assert set(GitHostAdapter.CAPABILITY_OPERATIONS) == set(GitHostCapability)
        for operations in GitHostAdapter.CAPABILITY_OPERATIONS.values():
            assert set(operations) <= set(GitHostAdapter.OPERATIONS)

    def test_the_contract_is_the_git_host_contract(self) -> None:
        contract = GitHostAdapter.CONTRACT

        assert contract.kind is RegistryKind.GIT_HOST
        assert contract.kind.group == "hscaffold.git_hosts"
        assert contract.operations == list(GitHostAdapter.OPERATIONS)

    def test_describe_gives_the_id_the_version_and_the_sorted_capabilities(self, git_config: GitConfig) -> None:
        description = FakeGitHost(git_config).describe()

        assert description.id == "fake"
        assert description.interface_version == GitHostAdapter.INTERFACE_VERSION
        assert description.capabilities == sorted(FakeGitHost.CAPABILITIES, key=lambda item: item.value)

    @pytest.mark.parametrize("operation", RESERVED)
    def test_an_agent_is_refused_a_reserved_operation_after_an_error_log(
        self, operation: str, git_config: GitConfig, caplog: pytest.LogCaptureFixture
    ) -> None:
        adapter = FakeGitHost(git_config, GitCaller.AGENT)

        with caplog.at_level(logging.DEBUG), pytest.raises(SEGitHostReservedError) as caught:
            adapter.check_caller(operation)

        assert caught.value.adapter_id == "fake"
        assert caught.value.operation == operation
        assert any(record.levelno == logging.ERROR and operation in record.getMessage() for record in caplog.records)

    @pytest.mark.parametrize("operation", RESERVED)
    def test_a_person_passes_a_reserved_operation(self, operation: str, git_config: GitConfig) -> None:
        FakeGitHost(git_config, GitCaller.PERSON).check_caller(operation)

    def test_an_agent_passes_an_operation_that_is_not_reserved(self, git_config: GitConfig) -> None:
        FakeGitHost(git_config, GitCaller.AGENT).check_caller("open_pull_request")

    @pytest.mark.parametrize("caller", [GitCaller.AGENT, GitCaller.PERSON])
    @pytest.mark.parametrize("branch", ["main", "develop", " main "])
    def test_check_branch_refuses_a_long_lived_branch_to_every_caller(
        self, caller: GitCaller, branch: str, git_config: GitConfig
    ) -> None:
        adapter = FakeGitHost(git_config, caller)

        with pytest.raises(SEGitHostReservedError) as caught:
            adapter.check_branch("push_branch", branch)

        assert caught.value.adapter_id == "fake"
        assert caught.value.operation == "push_branch"
        assert branch.strip() in str(caught.value)

    @pytest.mark.parametrize("caller", [GitCaller.AGENT, GitCaller.PERSON])
    @pytest.mark.parametrize("branch", ["main", "develop"])
    def test_push_branch_refuses_a_long_lived_branch_to_every_caller(
        self, caller: GitCaller, branch: str, git_config: GitConfig
    ) -> None:
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(FakeGitHost(git_config, caller).push_branch(branch))

    @pytest.mark.parametrize("caller", [GitCaller.AGENT, GitCaller.PERSON])
    @pytest.mark.parametrize("branch", ["main", "develop"])
    def test_delete_branch_refuses_a_long_lived_branch_to_every_caller(
        self, caller: GitCaller, branch: str, git_config: GitConfig
    ) -> None:
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(FakeGitHost(git_config, caller).delete_branch(branch))

    def test_the_long_lived_branches_follow_the_git_section(self) -> None:
        config = GitConfig.model_validate({"host": GitHost.PLAIN, "main-branch": "trunk", "development-branch": "next"})
        adapter = FakeGitHost(config)

        assert adapter.long_lived_branches() == ["trunk", "next"]
        with pytest.raises(SEGitHostReservedError):
            asyncio.run(adapter.push_branch("trunk"))
        adapter.check_branch("push_branch", "main")

    @pytest.mark.parametrize("caller", [GitCaller.AGENT, GitCaller.PERSON])
    def test_a_feature_branch_is_accepted(self, caller: GitCaller, git_config: GitConfig) -> None:
        adapter = FakeGitHost(git_config, caller)

        adapter.check_branch("push_branch", "feature/x")
        asyncio.run(adapter.push_branch("feature/x"))
        asyncio.run(adapter.delete_branch("feature/x"))

    def test_a_degradation_is_returned_and_logged_once_as_a_warning(
        self, git_config: GitConfig, caplog: pytest.LogCaptureFixture
    ) -> None:
        adapter = FakeGitHost(git_config)

        with caplog.at_level(logging.DEBUG):
            result = adapter.degrade("enable_automerge", "No automerge here.", "Merge by hand.")

        assert result == Degradation(
            operation="enable_automerge", reason="No automerge here.", instead="Merge by hand."
        )
        warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
        assert len(warnings) == 1
        assert "enable_automerge" in warnings[0].getMessage()

    def test_a_host_without_automerge_returns_a_degradation(self, git_config: GitConfig) -> None:
        assert isinstance(asyncio.run(LimitedGitHost(git_config).enable_automerge(1)), Degradation)

    def test_the_source_holds_no_host_value_as_a_quoted_string(self) -> None:
        source = Path(__file__).resolve().parents[4] / "src" / "hscaffold" / "extension" / "adapter" / "git" / "host.py"
        text = source.read_text(encoding="utf-8")

        for host in GitHost:
            assert f'"{host.value}"' not in text
            assert f"'{host.value}'" not in text
