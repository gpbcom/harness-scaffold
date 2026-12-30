from __future__ import annotations

# Standard library imports
import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from types import ModuleType
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.exception import SERegistryDuplicateNameError
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestRegistryListingEntry:
    ROOT = Path(__file__).resolve().parents[3]
    SCRIPT = ROOT / "packaging/freeze/registry_listing_entry.py"

    def _load(self) -> ModuleType:
        spec = importlib.util.spec_from_file_location("registry_listing_entry", self.SCRIPT)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _registry(self, site: Path) -> Registry:
        return Registry(paths=[str(site)])

    def _listing(self, site: Path) -> Dict[str, List[str]]:
        entry = self._load().RegistryListingEntry(registry=self._registry(site))
        return {listed.kind.value: listed.names for listed in entry.listing()}

    def _text(self, site: Path) -> str:
        entry = self._load().RegistryListingEntry(registry=self._registry(site))
        text: str = entry.text()
        return text

    def test_an_empty_site_lists_every_kind_with_no_name(self, tmp_path: Path) -> None:
        assert self._listing(tmp_path) == {kind.value: [] for kind in RegistryKind}

    def test_the_listing_holds_one_entry_per_kind_in_the_order_of_the_registry(self, tmp_path: Path) -> None:
        listing = self._load().RegistryListingEntry(registry=self._registry(tmp_path)).listing()
        assert [listed.kind for listed in listing] == list(self._registry(tmp_path).kinds())

    def test_the_text_of_an_empty_site_is_the_same_line_as_before(self, tmp_path: Path) -> None:
        line = '{"ai-tool": [], "capture": [], "git-host": [], "language-pack": [], "pm-tool": []}\n'
        assert self._text(tmp_path) == line

    def test_names_declared_out_of_order_come_back_sorted(self, tmp_path: Path) -> None:
        package = ThrowAwayPackage(tmp_path, "listing-sorted")
        for name in ("zig", "ada", "cobol"):
            package.declare(RegistryKind.LANGUAGE_PACK.group, name, "listing_sorted:Pack")
        package.install()
        expected: Dict[str, List[str]] = {kind.value: [] for kind in RegistryKind}
        expected[RegistryKind.LANGUAGE_PACK.value] = ["ada", "cobol", "zig"]
        assert self._listing(tmp_path) == expected

    @pytest.mark.parametrize("kind", list(RegistryKind))
    def test_a_target_whose_module_does_not_exist_is_still_listed(self, tmp_path: Path, kind: RegistryKind) -> None:
        package = ThrowAwayPackage(tmp_path, "listing-missing")
        package.declare(kind.group, "ghost", "no_such_module_here:Thing").install()
        assert self._listing(tmp_path)[kind.value] == ["ghost"]

    def test_two_packages_declaring_one_name_raise_a_duplicate_error(self, tmp_path: Path) -> None:
        group = RegistryKind.GIT_HOST.group
        ThrowAwayPackage(tmp_path, "listing-one").declare(group, "same", "listing_one:Host").install()
        ThrowAwayPackage(tmp_path, "listing-two").declare(group, "same", "listing_two:Host").install()
        with pytest.raises(SERegistryDuplicateNameError):
            self._listing(tmp_path)

    def test_the_text_is_one_sorted_json_line_ending_with_one_newline(self, tmp_path: Path) -> None:
        package = ThrowAwayPackage(tmp_path, "listing-text")
        package.declare(RegistryKind.PM_TOOL.group, "jira", "listing_text:Pm").install()
        text = self._text(tmp_path)
        listing = self._listing(tmp_path)
        assert text == json.dumps(listing, sort_keys=True) + "\n"
        assert text.count("\n") == 1
        assert text.endswith("\n")
        assert json.loads(text) == listing

    def test_the_default_constructor_uses_the_installed_registry(self) -> None:
        registry = Registry()
        expected = {kind.value: registry.names(kind) for kind in registry.kinds()}
        listing = self._load().RegistryListingEntry().listing()
        assert {listed.kind.value: listed.names for listed in listing} == expected

    def test_running_the_script_prints_the_default_text_and_exits_zero(self) -> None:
        completed = subprocess.run([sys.executable, str(self.SCRIPT)], capture_output=True, timeout=60)
        assert completed.returncode == 0
        output = completed.stdout.decode("utf-8").replace("\r\n", "\n")
        assert output == self._load().RegistryListingEntry().text()
