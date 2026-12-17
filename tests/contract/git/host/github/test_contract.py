from __future__ import annotations

# Standard library imports
from typing import Type

# First-party imports
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from tests.contract.git.host.contract import GitHostContract
from tests.contract.git.host.github.replay.server import GitHubReplay


class TestGitHubContract:
    contract = GitHostContract()

    def test_every_operation_and_hook_is_present_callable_and_not_abstract(
        self, github_class: Type[GitHubAdapter]
    ) -> None:
        self.contract.check_operations(github_class)

    def test_the_interface_version_is_one_the_contract_accepts(
        self, github_class: Type[GitHubAdapter], git_config: GitConfig, token: str
    ) -> None:
        self.contract.check_interface_version(github_class(git_config, GitCaller.PERSON))

    def test_the_description_holds_the_identifier_and_the_sorted_capabilities(
        self, github_class: Type[GitHubAdapter], git_config: GitConfig, token: str
    ) -> None:
        self.contract.check_description(github_class(git_config, GitCaller.PERSON))

    def test_each_operation_of_a_missing_capability_degrades_naming_itself(
        self,
        github_class: Type[GitHubAdapter],
        git_config: GitConfig,
        harness_config: HarnessConfig,
        replay: GitHubReplay,
        token: str,
    ) -> None:
        self.contract.check_degradations(github_class(git_config, GitCaller.PERSON), harness_config)
        assert replay.unmatched == []

    def test_an_agent_never_runs_a_reserved_operation_and_no_one_touches_a_long_lived_branch(
        self, github_class: Type[GitHubAdapter], git_config: GitConfig, replay: GitHubReplay, token: str
    ) -> None:
        self.contract.check_reserved(github_class, git_config)
        assert replay.unmatched == []

    def test_the_reserved_and_the_agent_operations_are_marked_apart(
        self, github_class: Type[GitHubAdapter], git_config: GitConfig, token: str
    ) -> None:
        self.contract.check_marked_apart(github_class(git_config, GitCaller.PERSON))

    def test_a_second_pull_request_for_the_same_branch_is_the_first_one(
        self, github_class: Type[GitHubAdapter], git_config: GitConfig, replay: GitHubReplay, token: str
    ) -> None:
        self.contract.check_idempotent_pull_request(github_class(git_config, GitCaller.PERSON))
        assert replay.unmatched == []

    def test_every_request_goes_under_the_api_path_with_the_bearer_token(
        self, github_class: Type[GitHubAdapter], git_config: GitConfig, replay: GitHubReplay, token: str
    ) -> None:
        self.contract.check_idempotent_pull_request(github_class(git_config, GitCaller.PERSON))
        self.contract.check_reserved(github_class, git_config)
        assert replay.requests
        for request in replay.requests:
            assert str(request["path"]).startswith("/api/v3/")
            assert request["authorization"] == f"Bearer {token}"
