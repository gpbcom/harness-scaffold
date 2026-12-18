from __future__ import annotations

import logging
from typing import ClassVar, List

import pytest

from hscaffold.extension.pack.python.python import PythonPack
from hscaffold.extension.pack.typescript.typescript import TypeScriptPack
from hscaffold.model.extension.pack.tree.language.language import TreeLanguage
from hscaffold.module.rule.exception import SERuleEnforcerRunError
from hscaffold.module.rule.structure.engine.sitter.sitter import TreeSitterEngine


class TestSitter:
    PY_QUERY: ClassVar[str] = (
        "(call function: (attribute object: (identifier) @client attribute: (identifier) @method) "
        '(#eq? @client "cursor") (#eq? @method "execute")) @violation'
    )
    TS_QUERY: ClassVar[str] = (
        "(call_expression function: (member_expression object: (identifier) @client "
        'property: (property_identifier) @method) (#eq? @client "sql") (#eq? @method "query")) @violation'
    )
    PYTHON: ClassVar[TreeLanguage] = PythonPack().tree_languages()[0]
    TYPESCRIPT: ClassVar[TreeLanguage] = TypeScriptPack().tree_languages()[0]
    TSX: ClassVar[TreeLanguage] = TypeScriptPack().tree_languages()[1]
    ALL: ClassVar[List[TreeLanguage]] = [PYTHON, TYPESCRIPT, TSX]
    PY_CALL: ClassVar[str] = 'cursor.execute("select 1")'
    TS_CALL: ClassVar[str] = 'sql.query("select 1");'

    def query(self, language: TreeLanguage) -> str:
        return self.PY_QUERY if language == self.PYTHON else self.TS_QUERY

    def call(self, language: TreeLanguage) -> str:
        return self.PY_CALL if language == self.PYTHON else self.TS_CALL

    def comment(self, language: TreeLanguage, text: str) -> str:
        return f"# {text}\n" if language == self.PYTHON else f"// {text}\n"

    def lines(self, language: TreeLanguage, source: str, query: str = "") -> List[int]:
        return TreeSitterEngine().lines(language, query or self.query(language), source)

    @pytest.mark.parametrize("language", ALL)
    def test_a_call_gives_its_line(self, language: TreeLanguage) -> None:
        source = f"x = 1\n{self.call(language)}\n"
        assert self.lines(language, source) == [2]

    @pytest.mark.parametrize("language", ALL)
    def test_a_source_without_the_call_gives_nothing(self, language: TreeLanguage) -> None:
        assert self.lines(language, "x = 1\ny = 2\n") == []

    @pytest.mark.parametrize("language", ALL)
    def test_the_words_in_a_comment_give_nothing(self, language: TreeLanguage) -> None:
        source = self.comment(language, self.call(language)) + "x = 1\n"
        assert self.lines(language, source) == []

    @pytest.mark.parametrize("language", ALL)
    def test_the_words_in_a_string_give_nothing(self, language: TreeLanguage) -> None:
        source = f"x = '{self.call(language).replace(chr(34), '')}'\n"
        assert self.lines(language, source) == []

    @pytest.mark.parametrize("language", ALL)
    def test_two_calls_on_two_lines_give_both_in_order(self, language: TreeLanguage) -> None:
        call = self.call(language)
        assert self.lines(language, f"{call}\nx = 1\n{call}\n") == [1, 3]

    @pytest.mark.parametrize("language", ALL)
    def test_two_calls_on_one_line_give_that_line_once(self, language: TreeLanguage) -> None:
        call = self.call(language)
        separator = "; "
        assert self.lines(language, f"x = 1\n{call}{separator}{call}\n") == [2]

    @pytest.mark.parametrize("language", ALL)
    def test_a_call_over_several_lines_gives_the_line_it_starts_on(self, language: TreeLanguage) -> None:
        source = "x = 1\ny = 2\n"
        if language == self.PYTHON:
            source += 'cursor.execute(\n    "select 1",\n    ()\n)\n'
        else:
            source += 'sql.query(\n  "select 1",\n  []\n);\n'
        assert self.lines(language, source) == [3]

    @pytest.mark.parametrize("language", ALL)
    def test_non_ascii_text_above_the_call_does_not_move_the_line(self, language: TreeLanguage) -> None:
        source = self.comment(language, "café 你好 \U0001f600") + self.call(language) + "\n"
        assert self.lines(language, source) == [2]

    def test_a_tsx_source_with_a_jsx_element_is_judged_with_tsx(self) -> None:
        source = 'const view = <div className="a">hello</div>;\nsql.query("select 1");\n'
        assert self.lines(self.TSX, source) == [2]

    @pytest.mark.parametrize("language", ALL)
    def test_an_empty_source_gives_nothing(self, language: TreeLanguage) -> None:
        assert self.lines(language, "") == []

    @pytest.mark.parametrize(
        "query",
        ["(call function: (", "(no_such_node_in_the_grammar) @violation", "", "(call)"],
    )
    def test_a_bad_query_is_refused(self, query: str) -> None:
        with pytest.raises(SERuleEnforcerRunError):
            TreeSitterEngine().lines(self.PYTHON, query, self.PY_CALL)

    def test_a_source_with_a_syntax_error_is_still_judged_and_warned(self, caplog: pytest.LogCaptureFixture) -> None:
        source = f"{self.PY_CALL}\ndef broken(:\n"
        with caplog.at_level(logging.DEBUG):
            result = self.lines(self.PYTHON, source)
        assert result == [1]
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_no_log_record_holds_the_source_or_the_query(self, caplog: pytest.LogCaptureFixture) -> None:
        source = f"secret_marker = 1\n{self.PY_CALL}\ndef broken(:\n"
        with caplog.at_level(logging.DEBUG):
            self.lines(self.PYTHON, source)
            with pytest.raises(SERuleEnforcerRunError):
                TreeSitterEngine().lines(self.PYTHON, "(secret_query_marker", source)
        text = "\n".join(record.getMessage() for record in caplog.records)
        assert caplog.records
        for forbidden in ("secret_marker", "secret_query_marker", "select 1", "@violation"):
            assert forbidden not in text
