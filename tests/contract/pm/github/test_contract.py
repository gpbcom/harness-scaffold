from __future__ import annotations

# Standard library imports
import inspect

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.github.github import GitHubProjectAdapter
from tests.contract.pm.contract import PmAdapterContract


class TestGitHubProjectContract:
    contract = PmAdapterContract()
    COROUTINES = [
        "check_access",
        "ensure_project",
        "columns",
        "check_columns",
        "create_item",
        "update_item",
        "read_item",
        "assignee",
        "comment",
        "comments",
        "list_items",
        "link",
        "move_item",
        "close_item",
        "ensure_milestone",
        "close_milestone",
        "ensure_labels",
        "assign",
        "unassign",
        "find_account",
        "remove_label",
        "file_issue",
    ]

    def test_the_adapter_declares_interface_version_two(self) -> None:
        assert GitHubProjectAdapter.INTERFACE_VERSION == "2"

    @pytest.mark.parametrize("operation", COROUTINES)
    def test_an_operation_that_calls_the_tool_is_a_coroutine(self, operation: str) -> None:
        assert inspect.iscoroutinefunction(getattr(GitHubProjectAdapter, operation))

    def test_every_operation_is_present_callable_and_not_abstract(self) -> None:
        self.contract.check_operations(GitHubProjectAdapter)

    def test_the_interface_version_is_one_the_contract_accepts(self, github_adapter: GitHubProjectAdapter) -> None:
        self.contract.check_interface_version(github_adapter)

    def test_creating_one_roadmap_id_twice_gives_one_item(self, github_adapter: GitHubProjectAdapter) -> None:
        self.contract.check_create_twice(github_adapter)

    def test_each_kind_of_link_gives_a_link_or_a_degradation(self, github_adapter: GitHubProjectAdapter) -> None:
        self.contract.check_link(github_adapter)

    def test_a_move_puts_the_item_in_the_column_of_the_state(self, github_adapter: GitHubProjectAdapter) -> None:
        self.contract.check_move_uses_mapping(github_adapter)

    def test_the_assignee_survives_a_move_and_a_close(self, github_adapter: GitHubProjectAdapter) -> None:
        self.contract.check_assignee(github_adapter)

    def test_a_second_account_cannot_claim_an_item(self, github_adapter: GitHubProjectAdapter) -> None:
        self.contract.check_second_claim(github_adapter)

    def test_filing_one_fingerprint_twice_gives_one_issue(self, github_adapter: GitHubProjectAdapter) -> None:
        self.contract.check_file_issue_twice(github_adapter)

    def test_every_degradation_names_the_adapter_and_hides_no_declared_capability(
        self, github_adapter: GitHubProjectAdapter
    ) -> None:
        self.contract.check_degradations(github_adapter)
