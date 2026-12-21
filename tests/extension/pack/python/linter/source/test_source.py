from __future__ import annotations

# Standard library imports
from typing import List

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.pack.python.linter.source.source import KeyLines


class TestKeyLines:
    def _lines(self, text: str) -> List[str]:
        return text.splitlines()

    def test_a_bare_key_under_a_toml_table_gives_its_line(self) -> None:
        lines = self._lines("[project]\nname = 'demo'\n\n[tool.ruff]\nline-length = 120\n")
        assert KeyLines(lines).line_of("tool.ruff", "line-length") == 5

    def test_a_quoted_key_gives_its_line(self) -> None:
        lines = self._lines('[tool.ruff]\nfix = true\n"line-length" = 120\n')
        assert KeyLines(lines).line_of("tool.ruff", "line-length") == 3

    def test_a_single_quoted_key_gives_its_line(self) -> None:
        lines = self._lines("[tool.ruff]\n'line-length' = 120\n")
        assert KeyLines(lines).line_of("tool.ruff", "line-length") == 2

    def test_a_dotted_key_gives_its_line(self) -> None:
        lines = self._lines('[tool.ruff]\nline-length = 100\nlint.select = ["E"]\n')
        assert KeyLines(lines).line_of("tool.ruff", "lint.select") == 3

    def test_a_key_of_the_top_level_gives_its_line(self) -> None:
        lines = self._lines('# a comment\nline-length = 120\n\n[lint]\nselect = ["E"]\n')
        assert KeyLines(lines).line_of("", "line-length") == 2

    def test_a_key_of_an_ini_section_gives_its_line(self) -> None:
        lines = self._lines("[metadata]\nname = demo\n\n[mypy]\nplugins = x\nstrict = True\n")
        assert KeyLines(lines).line_of("mypy", "strict") == 6

    def test_a_key_of_another_section_is_not_taken(self) -> None:
        lines = self._lines("[metadata]\nstrict = False\n\n[mypy]\nstrict = True\n")
        assert KeyLines(lines).line_of("mypy", "strict") == 5

    def test_a_key_of_a_table_that_follows_is_not_taken_for_the_top_level(self) -> None:
        lines = self._lines('[lint]\nselect = ["E"]\n')
        assert KeyLines(lines).line_of("", "select") == 1

    @pytest.mark.parametrize(
        ("section", "key"),
        [("tool.ruff", "missing"), ("tool.absent", "line-length"), ("", "line-length")],
    )
    def test_a_key_that_is_not_found_gives_line_one(self, section: str, key: str) -> None:
        lines = self._lines("[tool.ruff]\nother = 1\n")
        assert KeyLines(lines).line_of(section, key) == 1

    def test_the_same_question_gives_the_same_line(self) -> None:
        keys = KeyLines(self._lines("[tool.ruff]\nline-length = 120\n"))
        assert keys.line_of("tool.ruff", "line-length") == keys.line_of("tool.ruff", "line-length")
