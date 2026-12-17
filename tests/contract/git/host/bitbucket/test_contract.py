from __future__ import annotations

# Standard library imports
from typing import Callable

# First-party imports
from hscaffold.extension.adapter.git.bitbucket.bitbucket import BitbucketAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller, GitHostCapability
from tests.contract.git.host.bitbucket.fake.adapter.adapter import RecordedBitbucketHost
from tests.contract.git.host.bitbucket.fake.server.server import RecordedBitbucketServer
from tests.contract.git.host.contract import GitHostContract


class TestBitbucketContract:
    contract = GitHostContract()

    def test_the_adapter_is_identified_as_bitbucket(self) -> None:
        assert BitbucketAdapter.ID == "bitbucket"

    def test_the_capabilities_are_exactly_the_four_bitbucket_has(self) -> None:
        capabilities = BitbucketAdapter.CAPABILITIES

        assert capabilities == {
            GitHostCapability.ACCOUNTS,
            GitHostCapability.BRANCH_PROTECTION,
            GitHostCapability.CHECK_STATUS,
            GitHostCapability.PULL_REQUESTS,
        }

    def test_every_operation_and_hook_is_present_callable_and_not_abstract(self) -> None:
        self.contract.check_operations(BitbucketAdapter)
        self.contract.check_operations(RecordedBitbucketHost)

    def test_the_interface_version_is_one_the_contract_accepts(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("contract")
        self.contract.check_interface_version(RecordedBitbucketHost(git_config, GitCaller.PERSON))

    def test_the_description_holds_the_identifier_and_the_sorted_capabilities(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("contract")
        self.contract.check_description(RecordedBitbucketHost(git_config, GitCaller.PERSON))

    def test_each_operation_of_a_missing_capability_degrades_naming_itself(
        self, git_config: GitConfig, harness_config: HarnessConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        server = serve("contract")
        self.contract.check_degradations(RecordedBitbucketHost(git_config, GitCaller.PERSON), harness_config)
        assert server.received == []

    def test_the_reserved_and_the_agent_operations_are_marked_apart(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("contract")
        self.contract.check_marked_apart(RecordedBitbucketHost(git_config, GitCaller.PERSON))

    def test_a_second_pull_request_for_the_same_branch_is_the_first_one(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("contract")
        self.contract.check_idempotent_pull_request(RecordedBitbucketHost(git_config, GitCaller.PERSON))

    def test_an_agent_never_runs_a_reserved_operation_and_no_one_touches_a_long_lived_branch(
        self, git_config: GitConfig, serve: Callable[[str], RecordedBitbucketServer]
    ) -> None:
        serve("contract")
        self.contract.check_reserved(RecordedBitbucketHost, git_config)
