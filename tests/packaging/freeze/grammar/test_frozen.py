from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import List

import pytest

from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack


class TestGrammarFrozen:
    ROOT = Path(__file__).resolve().parents[4]

    def _frozen(self, monkeypatch: pytest.MonkeyPatch) -> List[str]:
        """Return FreezeSetup's frozen packages, with a stand-in for cx_Freeze, which is not installed here."""
        stand_in = ModuleType("cx_Freeze")
        stand_in.Executable = object  # type: ignore[attr-defined]
        stand_in.setup = object  # type: ignore[attr-defined]
        monkeypatch.setitem(sys.modules, "cx_Freeze", stand_in)
        spec = importlib.util.spec_from_file_location(
            "freeze_setup_under_test", self.ROOT / "packaging" / "freeze" / "freeze_setup.py"
        )
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.FreezeSetup(self.ROOT).frozen_packages()

    def _named_modules(self) -> List[str]:
        """Return the top-level modules the shipped packs name for their grammars."""
        names: List[str] = []
        for pack in (PythonPack(), TypeScriptPack()):
            names.extend(language.module.split(".")[0] for language in pack.tree_languages())
        return names

    def test_the_packs_name_some_grammar_modules(self) -> None:
        assert self._named_modules()

    def test_every_grammar_module_a_pack_names_is_frozen(self, monkeypatch: pytest.MonkeyPatch) -> None:
        missing = sorted(set(self._named_modules()) - set(self._frozen(monkeypatch)))

        assert missing == []
