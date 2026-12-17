from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.registry.entry_point import EntryPointScanner
from hscaffold.extension.registry.exception import SERegistryContractError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.contract.language.pack.fake.pack import FakeLanguagePack
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestLanguagePackRegistration:
    def _registry(self, site: Path) -> Registry:
        return Registry(contracts=[LanguagePack.CONTRACT], scanner=EntryPointScanner(paths=[str(site)]))

    def test_a_pack_declared_in_the_group_is_listed_and_loaded_without_changing_the_engine(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        target = "tests.contract.language.pack.fake.pack:FakeLanguagePack"
        install_package("fake-pack").declare(RegistryKind.LANGUAGE_PACK.group, "fake", target).install()
        registry = self._registry(site)

        assert RegistryKind.LANGUAGE_PACK.group == "hscaffold.language_packs"
        assert registry.names(RegistryKind.LANGUAGE_PACK) == ["fake"]
        assert registry.get(RegistryKind.LANGUAGE_PACK, "fake") is FakeLanguagePack

    def test_a_pack_missing_the_scan_operation_is_refused_naming_it(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        module = f"{site.name}_no_scan"
        source = (
            "from tests.contract.language.pack.fake.incomplete_language_pack import IncompleteLanguagePack\n"
            'Pack = IncompleteLanguagePack().without("scan")\n'
        )
        package = install_package("no-scan-pack").module(module, source)
        package.declare(RegistryKind.LANGUAGE_PACK.group, "no-scan", f"{module}:Pack").install()

        with pytest.raises(SERegistryContractError) as caught:
            self._registry(site).get(RegistryKind.LANGUAGE_PACK, "no-scan")

        assert "scan" in str(caught.value)
