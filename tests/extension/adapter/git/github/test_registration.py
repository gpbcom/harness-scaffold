from __future__ import annotations

# First-party imports
from hscaffold.extension.adapter.git.github.github import GitHubAdapter
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.registry.enums import RegistryKind


class TestGitHubRegistration:
    def test_the_installed_registry_lists_github(self) -> None:
        registry = Registry(contracts=[GitHostAdapter.CONTRACT])

        assert "github" in registry.names(RegistryKind.GIT_HOST)

    def test_the_installed_registry_loads_the_github_adapter(self) -> None:
        registry = Registry(contracts=[GitHostAdapter.CONTRACT])

        assert registry.get(RegistryKind.GIT_HOST, "github") is GitHubAdapter

    def test_the_lookup_gives_the_github_adapter_for_the_github_host(self, harness_config: HarnessConfig) -> None:
        assert harness_config.git.host.value == "github"
        assert AdapterLookup().git_host_class(harness_config) is GitHubAdapter
