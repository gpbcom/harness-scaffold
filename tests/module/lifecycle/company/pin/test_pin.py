from __future__ import annotations

# Standard library imports
from asyncio import run
from pathlib import Path
from typing import Callable

# First-party imports
from hscaffold.model.extension.registry.source.enums import PackKind
from hscaffold.module.lifecycle.company.pin.pin import CompanyPins
from tests.extension.registry.source.local_source import LocalSource
from tests.module.lifecycle.company.helpers import (
    a_rule_pack,
    engine_source,
    install_pack,
    lock_of,
    publish,
    versions_of,
)


class TestCompanyPins:
    def _company_folder(self, tmp_path: Path, lock: str) -> Path:
        folder = tmp_path / "company"
        folder.mkdir()
        (folder / "hscaffold.lock").write_bytes(lock.encode("utf-8"))
        return folder

    def _pins(self, root: Path) -> CompanyPins:
        return CompanyPins(root, source=engine_source(root))

    def test_a_company_without_a_lock_pins_nothing(self, tmp_path: Path, root: Path) -> None:
        folder = tmp_path / "company"
        folder.mkdir()
        assert self._pins(root).missing(folder) == []
        assert run(self._pins(root).install(folder)) == []

    def test_the_company_pins_the_project_lacks_are_missing(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path, root: Path
    ) -> None:
        demo = a_rule_pack(local_source, "demo")
        other = a_rule_pack(local_source, "other", "other")
        lock = lock_of(tmp_path / "scratch", [(PackKind.RULE, demo), (PackKind.RULE, other)])
        folder = self._company_folder(tmp_path, lock)
        install_pack(root, other, PackKind.RULE)
        assert [pin.name for pin in self._pins(root).missing(folder)] == ["demo"]

    def test_a_company_pin_of_a_company_is_never_missing(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path, root: Path
    ) -> None:
        company = publish(local_source("company"), "1.0.0")
        demo = a_rule_pack(local_source, "demo")
        lock = lock_of(tmp_path / "scratch", [(PackKind.COMPANY, company), (PackKind.RULE, demo)])
        folder = self._company_folder(tmp_path, lock)
        assert [pin.kind for pin in self._pins(root).missing(folder)] == [PackKind.RULE]

    def test_installing_adds_the_missing_pins_at_their_company_version(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path, root: Path
    ) -> None:
        demo = a_rule_pack(local_source, "demo")
        folder = self._company_folder(tmp_path, lock_of(tmp_path / "scratch", [(PackKind.RULE, demo)]))
        demo.with_file("rules/one.md", "newer\n").tag("1.1.0")
        installed = run(self._pins(root).install(folder))
        assert [(pin.name, pin.source, pin.version) for pin in installed] == [("demo", demo.url, "1.0.0")]
        assert engine_source(root).pinned() == installed

    def test_a_project_pin_of_the_same_kind_and_name_is_never_replaced(
        self, local_source: Callable[[str], LocalSource], tmp_path: Path, root: Path
    ) -> None:
        theirs = a_rule_pack(local_source, "theirs")
        folder = self._company_folder(tmp_path, lock_of(tmp_path / "scratch", [(PackKind.RULE, theirs)]))
        ours = a_rule_pack(local_source, "ours")
        kept = install_pack(root, ours, PackKind.RULE)
        pins = self._pins(root)
        assert pins.missing(folder) == []
        assert run(pins.install(folder)) == []
        assert engine_source(root).pinned() == [kept]
        assert versions_of(root) == {"demo": "1.0.0"}
