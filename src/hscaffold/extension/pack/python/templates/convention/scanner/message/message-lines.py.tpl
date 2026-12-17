from __future__ import annotations

import ast
import re
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Union

from tests.convention.base.scanner import RuleScanner


class MessageLineScanner(RuleScanner):
    """A message of several sentences has one sentence per source line, its first line ending with ``# noqa: E501``.

    A message is the first argument of a log call or of an ``SE`` exception, a string or an f-string.
    """

    RULE: ClassVar[str] = "message-lines"
    TITLE: ClassVar[str] = "message lines"

    LOG_METHODS: ClassVar[FrozenSet[str]] = frozenset({"debug", "info", "warning", "error", "critical", "exception"})
    SECOND_SENTENCE: ClassVar[re.Pattern[str]] = re.compile(r"""[.!?]["']?\s+["']?[A-Z0-9]""")
    SENTENCE_END: ClassVar[re.Pattern[str]] = re.compile(r"""[.!?]\s*["']\s*(#.*)?$""")
    NOQA: ClassVar[str] = "# noqa: E501"

    def _message(self, node: ast.Call) -> Union[ast.Constant, ast.JoinedStr, None]:
        function = node.func
        logs = isinstance(function, ast.Attribute) and function.attr in self.LOG_METHODS
        raises = self.name_of(function).startswith("SE")
        if not node.args or not (logs or raises):
            return None
        first = node.args[0]
        if isinstance(first, ast.JoinedStr) or (isinstance(first, ast.Constant) and isinstance(first.value, str)):
            return first
        return None

    def _breaches_of(self, path: Path, message: Union[ast.Constant, ast.JoinedStr], lines: List[str]) -> List[str]:
        found: List[str] = []
        end = message.end_lineno or message.lineno
        for number in range(message.lineno, end + 1):
            code = lines[number - 1].split(self.NOQA)[0]
            if self.SECOND_SENTENCE.search(code[message.col_offset if number == message.lineno else 0 :]):
                found.append(f"{self.where(path, number)} holds two sentences on one line")
        first = lines[message.lineno - 1]
        if end > message.lineno and self.SENTENCE_END.search(first) and self.NOQA not in first:
            found.append(
                f"{self.where(path, message.lineno)} starts a message of several sentences without {self.NOQA}"
            )
        return found

    def breaches(self) -> List[str]:
        found: List[str] = []
        for path in self.source_files():
            text = path.read_text(encoding="utf-8")
            lines = text.splitlines()
            for node in ast.walk(ast.parse(text)):
                message = self._message(node) if isinstance(node, ast.Call) else None
                if message is not None:
                    found.extend(self._breaches_of(path, message, lines))
        return sorted(set(found))
