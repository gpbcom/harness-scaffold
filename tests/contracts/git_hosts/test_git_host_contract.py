from __future__ import annotations

# Standard library imports
from typing import Type

# First-party imports
from hscaffold.adapters.git.git_host import GitHostAdapter
from hscaffold.models.config.git.git_config import GitConfig
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.git_adapters.enums import GitCaller
from tests.contracts.git_hosts.git_host_contract import GitHostContract


class TestGitHostContract:
    contract = GitHostContract()

    def test_every_operation_and_hook_is_present_callable_and_not_abstract(
        self, adapter_class: Type[GitHostAdapter]
    ) -> None:
        self.contract.check_operations(adapter_class)

    def test_the_interface_version_is_one_the_contract_accepts(
        self, adapter_class: Type[GitHostAdapter], git_config: GitConfig
    ) -> None:
        self.contract.check_interface_version(adapter_class(git_config, GitCaller.PERSON))

    def test_the_description_holds_the_identifier_and_the_sorted_capabilities(
        self, adapter_class: Type[GitHostAdapter], git_config: GitConfig
    ) -> None:
        self.contract.check_description(adapter_class(git_config, GitCaller.PERSON))

    def test_each_operation_of_a_missing_capability_degrades_naming_itself(
        self, adapter_class: Type[GitHostAdapter], git_config: GitConfig, harness_config: HarnessConfig
    ) -> None:
        self.contract.check_degradations(adapter_class(git_config, GitCaller.PERSON), harness_config)

    def test_an_agent_never_runs_a_reserved_operation_and_no_one_touches_a_long_lived_branch(
        self, adapter_class: Type[GitHostAdapter], git_config: GitConfig
    ) -> None:
        self.contract.check_reserved(adapter_class, git_config)

    def test_the_reserved_and_the_agent_operations_are_marked_apart(
        self, adapter_class: Type[GitHostAdapter], git_config: GitConfig
    ) -> None:
        self.contract.check_marked_apart(adapter_class(git_config, GitCaller.PERSON))

    def test_a_second_pull_request_for_the_same_branch_is_the_first_one(
        self, adapter_class: Type[GitHostAdapter], git_config: GitConfig
    ) -> None:
        self.contract.check_idempotent_pull_request(adapter_class(git_config, GitCaller.PERSON))
