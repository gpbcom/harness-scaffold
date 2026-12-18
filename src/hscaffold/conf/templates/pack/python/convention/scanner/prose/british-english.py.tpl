from __future__ import annotations

import ast
import io
import re
import tokenize
from pathlib import Path
from typing import ClassVar, Iterator, List, Tuple

from tests.convention.base.scanner import RuleScanner


class BritishEnglishScanner(RuleScanner):
    """The prose of ``src/``, its docstrings and comments, is in British English: ``colour``, ``initialise``.

    Code in double backticks is left out, and so is a word joined to a path, a dot or an underscore, which names code.
    """

    RULE: ClassVar[str] = "british-english"
    TITLE: ClassVar[str] = "British English"
    STEMS: ClassVar[Tuple[str, ...]] = (
        "analyz", "authoriz", "categoriz", "customiz", "emphasiz", "finaliz", "generaliz", "initializ", "materializ",
        "maximiz", "minimiz", "normaliz", "optimiz", "organiz", "prioritiz", "realiz", "recogniz", "serializ",
        "specializ", "standardiz", "summariz", "synchroniz", "utiliz", "visualiz",
    )  # fmt: skip
    WORDS: ClassVar[Tuple[str, ...]] = (
        "behavior", "behaviors", "catalog", "catalogs", "center", "centered", "color", "colored", "colors", "favorite",
        "honor", "labeled", "labeling", "canceled", "canceling", "modeled", "modeling",
    )  # fmt: skip
    CODE: ClassVar[re.Pattern[str]] = re.compile(r"``.*?``|`[^`]*`")

    def _pattern(self) -> re.Pattern[str]:
        stems = "|".join(f"{stem}\\w*" for stem in self.STEMS)
        words = "|".join(self.WORDS)
        return re.compile(rf"(?<![\w/._-])({stems}|{words})(?![\w/._(-])", re.IGNORECASE)

    def _prose(self, path: Path) -> Iterator[Tuple[int, str]]:
        text = path.read_text(encoding="utf-8")
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                docstring = ast.get_docstring(node, clean=False)
                if docstring and node.body:
                    start = node.body[0].lineno
                    for offset, line in enumerate(docstring.split("\n")):
                        yield start + offset, line
        for token in tokenize.generate_tokens(io.StringIO(text).readline):
            if token.type == tokenize.COMMENT:
                yield token.start[0], token.string

    def breaches(self) -> List[str]:
        found: List[str] = []
        pattern = self._pattern()
        for path in self.source_files():
            for number, line in self._prose(path):
                for match in pattern.finditer(self.CODE.sub("", line)):
                    found.append(f"{self.where(path, number)} writes the American {match.group(1)!r}")
        return sorted(set(found))
