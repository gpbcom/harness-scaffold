from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.entry_point import EntryPointScanner
from hscaffold.extension.registry.exception import SERegistryDuplicateNameError
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestEntryPointScanner:
    @pytest.mark.parametrize("kind", list(RegistryKind))
    def test_an_entry_point_of_each_kind_is_found_with_its_package_and_version(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage], kind: RegistryKind
    ) -> None:
        install_package("scan-one").declare(kind.group, "alpha", "scan_one:Alpha").install()
        entries = EntryPointScanner(paths=[str(site)]).scan(kind)
        assert [(e.kind, e.name, e.target, e.package, e.package_version) for e in entries] == [
            (kind, "alpha", "scan_one:Alpha", "scan-one", "1.0.0")
        ]
        assert entries[0].interface_version is None

    def test_entries_come_back_sorted_by_name(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        group = RegistryKind.PM_TOOL.group
        install_package("scan-sorted").declare(group, "zeta", "m:Z").declare(group, "alpha", "m:A").install()
        entries = EntryPointScanner(paths=[str(site)]).scan(RegistryKind.PM_TOOL)
        assert [e.name for e in entries] == ["alpha", "zeta"]

    def test_a_group_of_another_kind_is_not_returned(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        install_package("scan-other").declare(RegistryKind.GIT_HOST.group, "github", "m:G").install()
        assert EntryPointScanner(paths=[str(site)]).scan(RegistryKind.AI_TOOL) == []

    def test_scanning_never_imports_the_target(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        module = f"{site.name}_boom"
        install_package("scan-boom").module(module, "raise RuntimeError('imported')\n").declare(
            RegistryKind.AI_TOOL.group, "boom", f"{module}:Boom"
        ).install()
        entries = EntryPointScanner(paths=[str(site)]).scan(RegistryKind.AI_TOOL)
        assert [e.name for e in entries] == ["boom"]

    def test_one_package_found_twice_gives_one_entry(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        install_package("scan-twice").declare(RegistryKind.GIT_HOST.group, "github", "m:G").install()
        entries = EntryPointScanner(paths=[str(site), str(site)]).scan(RegistryKind.GIT_HOST)
        assert [e.name for e in entries] == ["github"]

    def test_two_packages_with_the_same_name_are_refused(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        group = RegistryKind.LANGUAGE_PACK.group
        install_package("scan-first").declare(group, "python", "m:A").install()
        install_package("scan-second").declare(group, "python", "m:B").install()
        with pytest.raises(SERegistryDuplicateNameError) as raised:
            EntryPointScanner(paths=[str(site)]).scan(RegistryKind.LANGUAGE_PACK)
        for text in ("python", RegistryKind.LANGUAGE_PACK.value, "scan-first", "scan-second"):
            assert text in raised.value.cause

    def test_the_paths_restrict_the_scan_to_those_folders(
        self, site: Path, tmp_path_factory: pytest.TempPathFactory, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        install_package("scan-here").declare(RegistryKind.PM_TOOL.group, "here", "m:H").install()
        elsewhere = tmp_path_factory.mktemp("elsewhere")
        ThrowAwayPackage(elsewhere, "scan-there").declare(RegistryKind.PM_TOOL.group, "there", "m:T").install()
        entries = EntryPointScanner(paths=[str(site)]).scan(RegistryKind.PM_TOOL)
        assert [e.name for e in entries] == ["here"]
