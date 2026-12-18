from __future__ import annotations

import ast
import sys
from pathlib import Path
from types import ModuleType
from typing import ClassVar, List, Type

import pytest

from hscaffold.extension.pack.pack import LanguagePack
from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage
from hscaffold.module.rule.exception import SERuleEnforcerRunError
from hscaffold.module.rule.structure.engine.sitter.sitter import TreeSitterEngine


class TestGrammar:
    PY_QUERY: ClassVar[str] = (
        "(call function: (attribute object: (identifier) @client attribute: (identifier) @method) "
        '(#eq? @client "cursor") (#eq? @method "execute")) @violation'
    )
    TS_QUERY: ClassVar[str] = (
        "(call_expression function: (member_expression object: (identifier) @client "
        'property: (property_identifier) @method) (#eq? @client "sql") (#eq? @method "query")) @violation'
    )
    PY_CALL: ClassVar[str] = 'cursor.execute("select 1")'
    TS_CALL: ClassVar[str] = 'sql.query("select 1");'
    SITTER: ClassVar[Path] = Path("src/hscaffold/module/rule/structure/engine/sitter/sitter.py")

    def made_up(self, module: str, function: str) -> TreeLanguage:
        return TreeLanguage(id="made-up", suffixes=[".mup"], module=module, function=function)

    def test_a_module_that_cannot_be_imported_is_refused(self) -> None:
        language = self.made_up("no_such_grammar_module_anywhere", "language")
        with pytest.raises(SERuleEnforcerRunError):
            TreeSitterEngine().lines(language, "(module) @violation", "x = 1\n")

    def test_a_module_without_the_function_is_refused(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setitem(sys.modules, "grammar_without_function", ModuleType("grammar_without_function"))
        language = self.made_up("grammar_without_function", "language")
        with pytest.raises(SERuleEnforcerRunError):
            TreeSitterEngine().lines(language, "(module) @violation", "x = 1\n")

    def test_a_function_that_fails_is_refused(self, monkeypatch: pytest.MonkeyPatch) -> None:
        module = ModuleType("grammar_that_fails")

        def language() -> int:
            raise RuntimeError("no grammar here")

        module.__dict__["language"] = language
        monkeypatch.setitem(sys.modules, "grammar_that_fails", module)
        with pytest.raises(SERuleEnforcerRunError):
            TreeSitterEngine().lines(self.made_up("grammar_that_fails", "language"), "(module) @violation", "x\n")

    @pytest.mark.parametrize("pack", [PythonPack, TypeScriptPack])
    def test_the_constructor_loads_no_grammar(self, pack: Type[LanguagePack], monkeypatch: pytest.MonkeyPatch) -> None:
        for language in pack().tree_languages():
            monkeypatch.delitem(sys.modules, language.module, raising=False)
        TreeSitterEngine()
        for language in pack().tree_languages():
            assert language.module not in sys.modules

    def test_the_engine_imports_tree_sitter_and_no_other_tree_sitter_package(self) -> None:
        root = Path(__file__).resolve().parents[6]
        tree = ast.parse((root / self.SITTER).read_text(encoding="utf-8"))
        names: List[str] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                names.append(node.module)
        sitter = {name for name in names if name.split(".")[0].startswith("tree_sitter")}
        assert sitter == {"tree_sitter"}

    @pytest.mark.parametrize(
        ("pack", "query", "call"),
        [(PythonPack, PY_QUERY, PY_CALL), (TypeScriptPack, TS_QUERY, TS_CALL)],
    )
    def test_a_query_on_the_languages_of_a_pack_gives_its_lines(
        self, pack: Type[LanguagePack], query: str, call: str
    ) -> None:
        languages = pack().tree_languages()
        assert languages
        for language in languages:
            assert TreeSitterEngine().lines(language, query, f"x = 1\n{call}\n") == [2]
