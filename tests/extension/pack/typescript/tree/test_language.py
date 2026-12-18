from __future__ import annotations

# Standard library imports
from importlib import import_module

# First-party imports
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage


class TestLanguage:
    def test_the_pack_declares_typescript_then_tsx(self) -> None:
        assert TypeScriptPack().tree_languages() == [
            TreeLanguage(
                id="typescript",
                suffixes=[".ts", ".mts", ".cts"],
                module="tree_sitter_typescript",
                function="language_typescript",
            ),
            TreeLanguage(id="tsx", suffixes=[".tsx"], module="tree_sitter_typescript", function="language_tsx"),
        ]

    def test_each_grammar_can_be_imported_and_returns_a_value(self) -> None:
        for language in TypeScriptPack().tree_languages():
            grammar = getattr(import_module(language.module), language.function)()

            assert grammar is not None
