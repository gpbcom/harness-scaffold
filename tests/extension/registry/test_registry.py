from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.extension.registry.exception import (
    SERegistryContractError,
    SERegistryDuplicateNameError,
    SERegistryImportError,
    SERegistryUnknownNameError,
)
from hscaffold.extension.registry.registry import Registry
from hscaffold.extension.registry.source.exception import SEPackSourceIndexUnsignedError
from hscaffold.extension.registry.source.source import PackSource
from hscaffold.model.core.config.harness.pack.index.index import PackIndexConfig
from hscaffold.model.extension.registry.contract.contract import RegistryContract
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.model.extension.registry.source.enums import PackKind
from tests.extension.registry.source.local_source import LocalSource
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestRegistry:
    def test_the_five_kinds_are_listed(self, site: Path) -> None:
        registry = Registry(paths=[str(site)])
        assert registry.kinds() == [
            RegistryKind.LANGUAGE_PACK,
            RegistryKind.GIT_HOST,
            RegistryKind.PM_TOOL,
            RegistryKind.AI_TOOL,
            RegistryKind.CAPTURE,
        ]

    def test_a_throw_away_package_is_listed_with_no_change_to_the_engine(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        group = RegistryKind.LANGUAGE_PACK.group
        install_package("reg-listed").declare(group, "cobol", "reg_listed:Pack").install()
        registry = Registry(paths=[str(site)])
        assert registry.names(RegistryKind.LANGUAGE_PACK) == ["cobol"]

    def test_a_first_party_like_name_and_a_third_party_one_are_found_the_same_way(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        kind = RegistryKind.LANGUAGE_PACK
        source = 'class Pack:\n    INTERFACE_VERSION = "1"\n'
        first, second = f"{site.name}_first", f"{site.name}_second"
        install_package("reg-first").module(first, source).declare(kind.group, "python", f"{first}:Pack").install()
        install_package("reg-second").module(second, source).declare(kind.group, "cobol", f"{second}:Pack").install()
        registry = Registry(paths=[str(site)])
        assert registry.names(kind) == ["cobol", "python"]
        assert registry.get(kind, "python").__name__ == "Pack"
        assert registry.get(kind, "cobol").__name__ == "Pack"

    def test_get_returns_the_class(self, site: Path, install_package: Callable[[str], ThrowAwayPackage]) -> None:
        kind = RegistryKind.LANGUAGE_PACK
        module = f"{site.name}_get"
        package = install_package("reg-get").module(module, 'class Pack:\n    INTERFACE_VERSION = "1"\n')
        package.declare(kind.group, "demo", f"{module}:Pack").install()
        implementation = Registry(paths=[str(site)]).get(kind, "demo")
        assert implementation.__name__ == "Pack"
        assert getattr(implementation, "INTERFACE_VERSION") == "1"  # noqa: B009

    def test_an_unknown_name_is_refused_with_the_installed_names(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        kind = RegistryKind.LANGUAGE_PACK
        install_package("reg-known").declare(kind.group, "python", "m:P").declare(kind.group, "go", "m:G").install()
        registry = Registry(paths=[str(site)])
        with pytest.raises(SERegistryUnknownNameError) as raised:
            registry.get(kind, "cobol")
        assert raised.value.exit_code == ExitCode.USAGE
        assert raised.value.exit_code == 2
        for text in ("cobol", "python", "go"):
            assert text in raised.value.cause

    def test_an_unsupported_interface_version_is_refused(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        kind = RegistryKind.LANGUAGE_PACK
        module = f"{site.name}_future"
        package = install_package("reg-future").module(module, 'class Pack:\n    INTERFACE_VERSION = "9"\n')
        package.declare(kind.group, "future", f"{module}:Pack").install()
        with pytest.raises(SERegistryContractError) as raised:
            Registry(paths=[str(site)]).get(kind, "future")
        assert "9" in raised.value.cause
        assert "1" in raised.value.cause

    def test_a_target_that_raises_on_import_is_refused_and_the_others_still_work(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        kind = RegistryKind.LANGUAGE_PACK
        bad, good = f"{site.name}_bad", f"{site.name}_good"
        install_package("reg-bad").module(bad, "raise RuntimeError('broken')\n").declare(
            kind.group, "bad", f"{bad}:Pack"
        ).install()
        install_package("reg-good").module(good, 'class Pack:\n    INTERFACE_VERSION = "1"\n').declare(
            kind.group, "good", f"{good}:Pack"
        ).install()
        registry = Registry(paths=[str(site)])
        with pytest.raises(SERegistryImportError) as raised:
            registry.get(kind, "bad")
        assert "reg-bad" in raised.value.cause
        assert registry.get(kind, "good").__name__ == "Pack"
        assert registry.names(kind) == ["bad", "good"]

    def test_a_target_that_is_not_a_class_is_refused(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        kind = RegistryKind.LANGUAGE_PACK
        module = f"{site.name}_value"
        package = install_package("reg-value").module(module, "Pack = 3\n")
        package.declare(kind.group, "value", f"{module}:Pack").install()
        with pytest.raises(SERegistryContractError):
            Registry(paths=[str(site)]).get(kind, "value")

    def test_describe_returns_the_entry_with_its_interface_version(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        kind = RegistryKind.LANGUAGE_PACK
        module = f"{site.name}_describe"
        package = install_package("reg-describe").module(module, 'class Pack:\n    INTERFACE_VERSION = "1"\n')
        package.declare(kind.group, "demo", f"{module}:Pack").install()
        entry = Registry(paths=[str(site)]).describe(kind, "demo")
        assert (entry.name, entry.package, entry.package_version) == ("demo", "reg-describe", "1.0.0")
        assert entry.target == f"{module}:Pack"
        assert entry.interface_version == "1"

    def test_check_returns_the_version(self, site: Path, install_package: Callable[[str], ThrowAwayPackage]) -> None:
        kind = RegistryKind.LANGUAGE_PACK
        module = f"{site.name}_check"
        package = install_package("reg-check").module(module, 'class Pack:\n    INTERFACE_VERSION = "1"\n')
        package.declare(kind.group, "demo", f"{module}:Pack").install()
        assert Registry(paths=[str(site)]).check(kind, "demo") == "1"

    def test_a_class_without_a_required_operation_is_refused(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        kind = RegistryKind.LANGUAGE_PACK
        module = f"{site.name}_noop"
        package = install_package("reg-noop").module(module, 'class Pack:\n    INTERFACE_VERSION = "1"\n')
        package.declare(kind.group, "noop", f"{module}:Pack").install()
        registry = Registry(
            contracts=[RegistryContract(kind=kind, operations=["run"])],
            paths=[str(site)],
        )
        with pytest.raises(SERegistryContractError):
            registry.get(kind, "noop")

    def test_reload_sees_a_package_installed_after_the_first_listing(
        self, site: Path, install_package: Callable[[str], ThrowAwayPackage]
    ) -> None:
        kind = RegistryKind.LANGUAGE_PACK
        registry = Registry(paths=[str(site)])
        assert registry.names(kind) == []
        install_package("reg-late").declare(kind.group, "late", "m:Late").install()
        registry.reload()
        assert registry.names(kind) == ["late"]

    def test_reload_raises_a_duplicate(self, site: Path, install_package: Callable[[str], ThrowAwayPackage]) -> None:
        kind = RegistryKind.LANGUAGE_PACK
        registry = Registry(paths=[str(site)])
        assert registry.names(kind) == []
        install_package("reg-one").declare(kind.group, "same", "m:A").install()
        install_package("reg-two").declare(kind.group, "same", "m:B").install()
        with pytest.raises(SERegistryDuplicateNameError):
            registry.reload()

    def test_pins_is_empty_when_there_is_no_lock(self, site: Path, tmp_path: Path) -> None:
        packs = PackSource(tmp_path / "project", engine_version="0.5.0")
        registry = Registry(paths=[str(site)], packs=packs)
        assert registry.pins() == []

    def test_kinds_still_lists_the_five_kinds_beside_a_pack_source(self, site: Path, tmp_path: Path) -> None:
        packs = PackSource(tmp_path / "project", engine_version="0.5.0")
        registry = Registry(paths=[str(site)], packs=packs)
        assert registry.kinds() == [
            RegistryKind.LANGUAGE_PACK,
            RegistryKind.GIT_HOST,
            RegistryKind.PM_TOOL,
            RegistryKind.AI_TOOL,
            RegistryKind.CAPTURE,
        ]

    def test_fetch_returns_the_preview_and_install_makes_the_pack_a_pin(self, site: Path, tmp_path: Path) -> None:
        origin = LocalSource(tmp_path / "sources" / "origin").with_manifest("rule", "demo", ">=0.4,<0.6")
        origin.with_file("rules/one.md", "one\n").tag("1.0.0", "none")
        packs = PackSource(tmp_path / "project", engine_version="0.5.0")
        registry = Registry(paths=[str(site)], packs=packs)
        preview = run(registry.fetch(PackKind.RULE, origin.url))
        assert preview.pin.name == "demo"
        assert preview.pin.version == "1.0.0"
        assert registry.pins() == []
        pin = packs.install(preview, trusted_name="demo")
        assert registry.pins() == [pin]

    def test_fetch_passes_the_indexes_on_to_the_preview(self, site: Path, tmp_path: Path) -> None:
        origin = LocalSource(tmp_path / "sources" / "index")
        origin.with_file("hscaffold-index.yaml", "packs: []\n").tag("1.0.0", "none")
        root = tmp_path / "project"
        registry = Registry(paths=[str(site)], packs=PackSource(root, engine_version="0.5.0"))
        indexes = [PackIndexConfig(url=origin.url, tag="1.0.0")]
        with pytest.raises(SEPackSourceIndexUnsignedError):
            run(registry.fetch(PackKind.RULE, "demo", indexes=indexes))
        assert not (root / "hscaffold.lock").exists()
