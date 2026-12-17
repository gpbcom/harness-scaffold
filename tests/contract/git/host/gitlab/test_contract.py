from __future__ import annotations

# Standard library imports
from typing import Dict

# Third-party imports
from pydantic import JsonValue

# First-party imports
from hscaffold.extension.adapter.git.gitlab.gitlab import GitLabAdapter
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.git.enums import GitCaller
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.git.host.contract import GitHostContract
from tests.contract.git.host.gitlab.recorded.server import RecordedGitLab


class TestGitLabContract:
    contract = GitHostContract()

    def _finish(self, server: RecordedGitLab) -> None:
        assert server.unmatched == []
        for request in server.received:
            path = request.split(" ", 1)[1]
            assert path.startswith("/api/v4/projects/hscaffold%2Fdemo") or path.startswith("/api/v4/user"), request

    def test_every_operation_and_hook_is_present_callable_and_not_abstract(self) -> None:
        self.contract.check_operations(GitLabAdapter)

    def test_the_interface_version_is_one_the_contract_accepts(
        self, gitlab_config: GitConfig, gitlab_token: str, recorded_gitlab: RecordedGitLab
    ) -> None:
        self.contract.check_interface_version(GitLabAdapter(gitlab_config, GitCaller.PERSON))
        self._finish(recorded_gitlab)

    def test_the_description_holds_the_identifier_and_the_sorted_capabilities(
        self, gitlab_config: GitConfig, gitlab_token: str, recorded_gitlab: RecordedGitLab
    ) -> None:
        self.contract.check_description(GitLabAdapter(gitlab_config, GitCaller.PERSON))
        self._finish(recorded_gitlab)

    def test_each_operation_of_a_missing_capability_degrades_naming_itself(
        self,
        gitlab_config: GitConfig,
        harness_config: HarnessConfig,
        gitlab_token: str,
        recorded_gitlab: RecordedGitLab,
    ) -> None:
        self.contract.check_degradations(GitLabAdapter(gitlab_config, GitCaller.PERSON), harness_config)
        self._finish(recorded_gitlab)

    def test_an_agent_never_runs_a_reserved_operation_and_no_one_touches_a_long_lived_branch(
        self, gitlab_config: GitConfig, gitlab_token: str, recorded_gitlab: RecordedGitLab
    ) -> None:
        self.contract.check_reserved(GitLabAdapter, gitlab_config)
        self._finish(recorded_gitlab)

    def test_the_reserved_and_the_agent_operations_are_marked_apart(
        self, gitlab_config: GitConfig, gitlab_token: str, recorded_gitlab: RecordedGitLab
    ) -> None:
        self.contract.check_marked_apart(GitLabAdapter(gitlab_config, GitCaller.PERSON))
        self._finish(recorded_gitlab)

    def test_a_second_pull_request_for_the_same_branch_is_the_first_one(
        self, gitlab_config: GitConfig, gitlab_token: str, recorded_gitlab: RecordedGitLab
    ) -> None:
        self.contract.check_idempotent_pull_request(GitLabAdapter(gitlab_config, GitCaller.PERSON))
        self._finish(recorded_gitlab)
        assert recorded_gitlab.received.count("POST /api/v4/projects/hscaffold%2Fdemo/merge_requests") == 1

    def test_the_default_registry_lists_gitlab_and_loads_its_adapter(self) -> None:
        registry = Registry(contracts=[GitHostAdapter.CONTRACT])

        assert "gitlab" in registry.names(RegistryKind.GIT_HOST)
        assert registry.get(RegistryKind.GIT_HOST, "gitlab") is GitLabAdapter

    def test_the_lookup_gives_the_gitlab_adapter_for_a_gitlab_host(self) -> None:
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["fake"],
            "git": {"host": "gitlab"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": "claude-code", "scope": "project"}],
        }

        assert AdapterLookup().git_host_class(HarnessConfig.model_validate(data)) is GitLabAdapter
