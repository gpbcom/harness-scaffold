from __future__ import annotations

# First-party imports
from hscaffold.adapter.git.github.github import GitHubAdapter
from hscaffold.adapter.git.host import GitHostAdapter
from hscaffold.adapter.git.host_resolver import HostResolver
from hscaffold.model.config.harness.config.config import HarnessConfig
from hscaffold.model.registry.enums import RegistryKind
from hscaffold.registry.registry import Registry


class TestGitHubRegistration:
    def test_the_installed_registry_lists_github(self) -> None:
        registry = Registry(contracts=[GitHostAdapter.CONTRACT])

        assert "github" in registry.names(RegistryKind.GIT_HOST)

    def test_the_installed_registry_loads_the_github_adapter(self) -> None:
        registry = Registry(contracts=[GitHostAdapter.CONTRACT])

        assert registry.get(RegistryKind.GIT_HOST, "github") is GitHubAdapter

    def test_the_resolver_gives_the_github_adapter_for_the_github_host(self, harness_config: HarnessConfig) -> None:
        assert harness_config.git.host.value == "github"
        assert HostResolver().adapter_class(harness_config) is GitHubAdapter
