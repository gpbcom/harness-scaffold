from __future__ import annotations

import logging
from pathlib import Path
from typing import ClassVar

import pytest

from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage
from hscaffold.model.module.rule.enforcer.enforcer import Enforcer
from hscaffold.model.module.rule.enums import EnforcerKind
from hscaffold.module.rule.exception import SERuleEnforcerRunError
from hscaffold.module.rule.structure.engine.sitter.sitter import TreeSitterEngine
from hscaffold.module.rule.structure.structure import StructureEnforcer
from tests.module.rule.structure.stand_in_engine import StandInEngine

QUERY = """\
(call function: (attribute object: (identifier) @client attribute: (identifier) @method)
  (#eq? @client "cursor") (#eq? @method "execute")) @violation
"""
SECRET = "secret_marker_text"


class TestStructure:
    PYTHON: ClassVar[TreeLanguage] = PythonPack().tree_languages()[0]
    TYPESCRIPT: ClassVar[TreeLanguage] = TypeScriptPack().tree_languages()[0]
    TSX: ClassVar[TreeLanguage] = TypeScriptPack().tree_languages()[1]

    @pytest.fixture
    def root(self, tmp_path: Path) -> Path:
        root = tmp_path.resolve()
        (root / "rules").mkdir()
        (root / "rules" / "query.scm").write_text(QUERY, encoding="utf-8")
        (root / "src").mkdir()
        (root / "src" / "broken.py").write_text(f"# {SECRET}\ncursor.execute('select 1')\n", encoding="utf-8")
        (root / "src" / "clean.py").write_text("value = 1\n", encoding="utf-8")
        return root

    def _enforcer(self, path: str = "rules/query.scm") -> Enforcer:
        return Enforcer(kind=EnforcerKind.STRUCTURE, path=path, what="Refuses a raw cursor call.")

    def test_a_line_from_the_engine_fails_the_file(self, root: Path) -> None:
        judge = StructureEnforcer(engine=StandInEngine([2]))
        outcome = judge.outcome(self._enforcer(), root, "src/broken.py")
        assert (outcome.failed, outcome.files) == (True, ["src/broken.py"])

    def test_no_line_from_the_engine_passes_the_file(self, root: Path) -> None:
        judge = StructureEnforcer(engine=StandInEngine([]))
        outcome = judge.outcome(self._enforcer(), root, "src/clean.py")
        assert (outcome.failed, outcome.files) == (False, [])

    def test_the_engine_receives_the_language_the_query_and_the_file(self, root: Path) -> None:
        engine = StandInEngine([])
        StructureEnforcer(engine=engine).outcome(self._enforcer(), root, "src/clean.py")
        assert engine.calls == [(self.PYTHON, QUERY, "value = 1\n")]

    @pytest.mark.parametrize(
        ("name", "language"),
        [
            ("a.py", PYTHON),
            ("a.pyi", PYTHON),
            ("a.ts", TYPESCRIPT),
            ("a.mts", TYPESCRIPT),
            ("a.cts", TYPESCRIPT),
            ("a.tsx", TSX),
            ("src/A.PY", PYTHON),
            ("src/A.TSX", TSX),
        ],
    )
    def test_the_language_follows_the_suffix_of_the_file(self, name: str, language: TreeLanguage) -> None:
        assert StructureEnforcer(engine=StandInEngine([])).language(name) == language

    @pytest.mark.parametrize("name", ["notes.txt", "Makefile", "src/dir.d/file"])
    def test_a_suffix_no_language_claims_is_refused(self, name: str) -> None:
        with pytest.raises(SERuleEnforcerRunError) as raised:
            StructureEnforcer(engine=StandInEngine([])).language(name)
        assert name in raised.value.cause

    def test_a_missing_query_file_is_refused(self, root: Path) -> None:
        judge = StructureEnforcer(engine=StandInEngine([]))
        with pytest.raises(SERuleEnforcerRunError) as raised:
            judge.outcome(self._enforcer("rules/absent.scm"), root, "src/clean.py")
        assert "absent.scm" in raised.value.cause

    def test_a_query_file_that_is_not_utf_8_is_refused(self, root: Path) -> None:
        (root / "rules" / "binary.scm").write_bytes(b"\xff\xfe\x00\xc3(")
        judge = StructureEnforcer(engine=StandInEngine([]))
        with pytest.raises(SERuleEnforcerRunError) as raised:
            judge.outcome(self._enforcer("rules/binary.scm"), root, "src/clean.py")
        assert "binary.scm" in raised.value.cause

    def test_a_missing_judged_file_is_refused(self, root: Path) -> None:
        judge = StructureEnforcer(engine=StandInEngine([]))
        with pytest.raises(SERuleEnforcerRunError) as raised:
            judge.outcome(self._enforcer(), root, "src/absent.py")
        assert "absent.py" in raised.value.cause

    def test_an_enforcer_without_a_path_is_refused(self, root: Path) -> None:
        enforcer = Enforcer.model_construct(kind=EnforcerKind.STRUCTURE, path=None, what="No path.")
        with pytest.raises(SERuleEnforcerRunError):
            StructureEnforcer(engine=StandInEngine([])).outcome(enforcer, root, "src/clean.py")

    def test_an_error_of_the_engine_goes_through_unchanged(self, root: Path) -> None:
        refusal = SERuleEnforcerRunError("The query is unusable.", "Fix the query.")
        judge = StructureEnforcer(engine=StandInEngine([], refusal))
        with pytest.raises(SERuleEnforcerRunError) as raised:
            judge.outcome(self._enforcer(), root, "src/clean.py")
        assert raised.value is refusal

    def test_the_default_engine_is_the_tree_sitter_one(self) -> None:
        assert isinstance(StructureEnforcer().engine, TreeSitterEngine)

    def test_a_real_python_file_with_the_call_is_flagged_and_one_without_passes(self, root: Path) -> None:
        judge = StructureEnforcer()
        broken = judge.outcome(self._enforcer(), root, "src/broken.py")
        clean = judge.outcome(self._enforcer(), root, "src/clean.py")
        assert (broken.failed, broken.files) == (True, ["src/broken.py"])
        assert (clean.failed, clean.files) == (False, [])

    def test_no_log_record_holds_the_text_of_a_file(self, root: Path, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.DEBUG):
            StructureEnforcer().outcome(self._enforcer(), root, "src/broken.py")
            judge = StructureEnforcer(engine=StandInEngine([1]))
            judge.outcome(self._enforcer(), root, "src/broken.py")
        assert SECRET not in caplog.text
        assert "cursor.execute" not in caplog.text
