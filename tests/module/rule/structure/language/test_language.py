from __future__ import annotations

import sys
from pathlib import Path
from types import ModuleType
from typing import List

import pytest

from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage
from hscaffold.model.extension.registry.enums import RegistryKind
from hscaffold.module.rule.structure.language.language import PackTreeLanguages
from tests.extension.registry.throw_away_package import ThrowAwayPackage


class TestLanguage:
    def test_the_real_registry_lists_the_languages_of_the_installed_packs_in_registry_order(self) -> None:
        registry = Registry()
        expected: List[TreeLanguage] = []
        for name in registry.names(RegistryKind.LANGUAGE_PACK):
            expected.extend(registry.get(RegistryKind.LANGUAGE_PACK, name)().tree_languages())
        found = PackTreeLanguages(registry).languages()
        assert found == expected
        assert PythonPack().tree_languages()[0] in found

    def test_no_registry_given_means_the_real_one(self) -> None:
        assert PackTreeLanguages().languages() == PackTreeLanguages(Registry()).languages()

    def test_a_pack_that_declares_no_language_gives_none(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        silent = type("SilentPack", (PythonPack,), {"tree_languages": lambda self: []})
        module = ModuleType("silent_pack_module")
        module.__dict__["SilentPack"] = silent
        monkeypatch.setitem(sys.modules, module.__name__, module)
        ThrowAwayPackage(tmp_path, "silent-pack").declare(
            RegistryKind.LANGUAGE_PACK.group, "silent", "silent_pack_module:SilentPack"
        ).install()
        registry = Registry(contracts=[LanguagePack.CONTRACT], paths=[str(tmp_path)])
        assert registry.names(RegistryKind.LANGUAGE_PACK) == ["silent"]
        assert PackTreeLanguages(registry).languages() == []
