from __future__ import annotations

# Standard library imports
from importlib import import_module

# First-party imports
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage


class TestLanguage:
    def test_the_pack_declares_python(self) -> None:
        assert PythonPack().tree_languages() == [
            TreeLanguage(id="python", suffixes=[".py", ".pyi"], module="tree_sitter_python", function="language")
        ]

    def test_each_grammar_can_be_imported_and_returns_a_value(self) -> None:
        for language in PythonPack().tree_languages():
            grammar = getattr(import_module(language.module), language.function)()

            assert grammar is not None
