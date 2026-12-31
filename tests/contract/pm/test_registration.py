from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.extension.registry.exception import SERegistryContractError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.pm.contract import PmAdapterContract
from tests.contract.pm.fake.tool import FakePmToolAdapter
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestPmAdapterRegistration:
    def _registry(self, site: Path) -> Registry:
        return Registry(contracts=[ProjectToolAdapter.CONTRACT], paths=[str(site)])

    def test_an_adapter_declared_in_the_group_is_listed_loaded_and_passes_every_check(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage], column_mapping: ColumnMapping
    ) -> None:
        target = "tests.contract.pm.fake.tool:FakePmToolAdapter"
        install_package("fake-pm").declare(RegistryKind.PM_TOOL.group, "fake", target).install()
        registry = self._registry(site)

        loaded = registry.get(RegistryKind.PM_TOOL, "fake")

        assert RegistryKind.PM_TOOL.group == "hscaffold.pm_tools"
        assert registry.names(RegistryKind.PM_TOOL) == ["fake"]
        assert loaded is FakePmToolAdapter
        PmAdapterContract().check_all(loaded, column_mapping)

    def test_an_adapter_missing_the_assign_operation_is_refused_naming_it(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        module = f"{site.name}_no_assign"
        source = (
            "from tests.contract.pm.fake.incomplete_pm_tool import IncompletePmTool\n"
            'Adapter = IncompletePmTool().without("assign")\n'
        )
        package = install_package("no-assign-pm").module(module, source)
        package.declare(RegistryKind.PM_TOOL.group, "no-assign", f"{module}:Adapter").install()

        with pytest.raises(SERegistryContractError) as caught:
            self._registry(site).get(RegistryKind.PM_TOOL, "no-assign")

        assert "'assign'" in str(caught.value)

    def test_a_version_two_adapter_is_accepted(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        target = "tests.contract.pm.fake.tool:FakePmToolAdapter"
        install_package("fake-pm-two").declare(RegistryKind.PM_TOOL.group, "fake", target).install()

        assert self._registry(site).check(RegistryKind.PM_TOOL, "fake") == "2"

    def test_an_adapter_declaring_version_one_is_refused(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        module = f"{site.name}_version_one"
        source = (
            "from tests.contract.pm.fake.tool import FakePmToolAdapter\n"
            "class Adapter(FakePmToolAdapter):\n"
            '    INTERFACE_VERSION = "1"\n'
        )
        package = install_package("version-one-pm").module(module, source)
        package.declare(RegistryKind.PM_TOOL.group, "version-one", f"{module}:Adapter").install()

        with pytest.raises(SERegistryContractError) as caught:
            self._registry(site).get(RegistryKind.PM_TOOL, "version-one")

        assert "needs interface version '1'" in str(caught.value)
        assert "speaks interface versions 2." in str(caught.value)
