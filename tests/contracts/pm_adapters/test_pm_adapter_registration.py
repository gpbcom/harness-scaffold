from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.adapters.pm.project_tool import ProjectToolAdapter
from hscaffold.models.pm_adapters.column_mappings.column_mapping import ColumnMapping
from hscaffold.models.registry.enums import RegistryKind
from hscaffold.registry.entry_point import EntryPointScanner
from hscaffold.registry.exceptions import SERegistryContractError
from hscaffold.registry.registry import Registry
from tests.contracts.pm_adapters.fakes.fake_pm_tool import FakePmToolAdapter
from tests.contracts.pm_adapters.pm_adapter_contract import PmAdapterContract
from tests.registry.throw_away_package import ThrowAwayPackage


class TestPmAdapterRegistration:
    def _registry(self, site: Path) -> Registry:
        return Registry(contracts=[ProjectToolAdapter.CONTRACT], scanner=EntryPointScanner(paths=[str(site)]))

    def test_an_adapter_declared_in_the_group_is_listed_loaded_and_passes_every_check(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage], column_mapping: ColumnMapping
    ) -> None:
        target = "tests.contracts.pm_adapters.fakes.fake_pm_tool:FakePmToolAdapter"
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
            "from tests.contracts.pm_adapters.fakes.incomplete_pm_tool import IncompletePmTool\n"
            'Adapter = IncompletePmTool().without("assign")\n'
        )
        package = install_package("no-assign-pm").module(module, source)
        package.declare(RegistryKind.PM_TOOL.group, "no-assign", f"{module}:Adapter").install()

        with pytest.raises(SERegistryContractError) as caught:
            self._registry(site).get(RegistryKind.PM_TOOL, "no-assign")

        assert "assign" in str(caught.value)
