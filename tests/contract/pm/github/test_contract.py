from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.pm.github.github import GitHubProjectAdapter
from tests.contract.pm.contract import PmAdapterContract


class TestGitHubProjectContract:
    contract = PmAdapterContract()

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
