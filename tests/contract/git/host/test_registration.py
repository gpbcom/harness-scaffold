from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.registry.entry_point import EntryPointScanner
from hscaffold.extension.registry.exception import SERegistryContractError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.git.config import GitConfig
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.git.host.contract import GitHostContract
from tests.contract.git.host.fake.host import FakeGitHost
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestGitHostRegistration:
    def _registry(self, site: Path) -> Registry:
        return Registry(contracts=[GitHostAdapter.CONTRACT], scanner=EntryPointScanner(paths=[str(site)]))

    def test_an_adapter_declared_in_the_group_is_listed_loaded_and_passes_the_contract(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage], git_config: GitConfig
    ) -> None:
        target = "tests.contract.git.host.fake.host:FakeGitHost"
        install_package("fake-host").declare(RegistryKind.GIT_HOST.group, "fake", target).install()
        registry = self._registry(site)

        loaded = registry.get(RegistryKind.GIT_HOST, "fake")

        assert RegistryKind.GIT_HOST.group == "hscaffold.git_hosts"
        assert registry.names(RegistryKind.GIT_HOST) == ["fake"]
        assert loaded is FakeGitHost
        GitHostContract().check_operations(loaded)
        GitHostContract().check_reserved(loaded, git_config)

    def test_an_adapter_missing_the_automerge_operation_is_refused_naming_it(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        module = f"{site.name}_no_automerge"
        source = (
            "from tests.contract.git.host.fake.incomplete_git_host import IncompleteGitHost\n"
            'Host = IncompleteGitHost().without("enable_automerge")\n'
        )
        package = install_package("no-automerge-host").module(module, source)
        package.declare(RegistryKind.GIT_HOST.group, "no-automerge", f"{module}:Host").install()

        with pytest.raises(SERegistryContractError) as caught:
            self._registry(site).get(RegistryKind.GIT_HOST, "no-automerge")

        assert "enable_automerge" in str(caught.value)
