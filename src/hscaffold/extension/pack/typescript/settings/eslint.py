from __future__ import annotations

# Standard library imports
import fnmatch
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Pattern, Tuple

# First-party imports
from hscaffold.extension.pack.typescript.settings.reader import SettingReader
from hscaffold.model.extension.pack.settings.setting import PackSetting


class EslintSettingReader(SettingReader):
    """Read the rules of an ESLint flat configuration, without evaluating it.

    Attributes:
        COMMAND (ClassVar[str]): The command that enforces the rules.
        QUOTES (ClassVar[str]): The characters that open a string.
        OPENERS (ClassVar[Dict[str, str]]): Each opening bracket with its closing one.
        WORD (ClassVar[Pattern[str]]): A bare word, a key or a number.
        STRING_SEVERITIES (ClassVar[Dict[str, str]]): The severities written as strings.
        NUMBER_SEVERITIES (ClassVar[Dict[str, str]]): The severities written as numbers.
        logger (Logger): The logger of the reader.
    """

    COMMAND: ClassVar[str] = "pnpm run lint"
    QUOTES: ClassVar[str] = "'\"`"
    OPENERS: ClassVar[Dict[str, str]] = {"{": "}", "[": "]", "(": ")"}
    WORD: ClassVar[Pattern[str]] = re.compile(r"(?:[A-Za-z0-9_$@\-]|/(?![/*]))+")
    STRING_SEVERITIES: ClassVar[Dict[str, str]] = {"warn": "warn", "error": "error"}
    NUMBER_SEVERITIES: ClassVar[Dict[str, str]] = {"1": "warn", "2": "error"}

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create one reader.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _string_end(self, file: Path, text: str, start: int, line: int) -> int:
        """Find the closing quote of a string.

        Args:
            file (Path): The file read.
            text (str): The text of the file.
            start (int): The index of the opening quote.
            line (int): The line of the opening quote.

        Returns:
            int: The index of the closing quote.

        Raises:
            SELanguagePackSettingsUnreadableError: If the string is not closed.
        """
        quote = text[start]
        index = start + 1
        while index < len(text):
            char = text[index]
            if char == "\\":
                index += 2
            elif char == quote:
                return index
            elif char == "\n" and quote != "`":
                break
            else:
                index += 1
        self.logger.error("Cannot parse %s at line %d: unterminated string.", self._name(file), line)
        raise self._unreadable(file, line)

    def _tokens(self, file: Path, text: str) -> List[Tuple[str, str, int]]:
        """Split the text in tokens, skipping comments and checking the brackets.

        Args:
            file (Path): The file read.
            text (str): The text of the file.

        Returns:
            List[Tuple[str, str, int]]: Each token as its kind (``string``, ``word`` or ``punct``), text and line.

        Raises:
            SELanguagePackSettingsUnreadableError: If a bracket is unbalanced or a string or comment is not closed.
        """
        tokens: List[Tuple[str, str, int]] = []
        stack: List[Tuple[str, int]] = []
        closers = {closer: opener for opener, closer in self.OPENERS.items()}
        index = 0
        line = 1
        while index < len(text):
            char = text[index]
            word = self.WORD.match(text, index)
            if char == "\n":
                line += 1
                index += 1
            elif char.isspace():
                index += 1
            elif text.startswith("//", index):
                end = text.find("\n", index)
                index = len(text) if end < 0 else end
            elif text.startswith("/*", index):
                end = text.find("*/", index + 2)
                if end < 0:
                    self.logger.error("Cannot parse %s at line %d: unterminated comment.", self._name(file), line)
                    raise self._unreadable(file, line)
                line += text.count("\n", index, end)
                index = end + 2
            elif char in self.QUOTES:
                end = self._string_end(file, text, index, line)
                tokens.append(("string", text[index + 1 : end], line))
                line += text.count("\n", index, end)
                index = end + 1
            elif word:
                tokens.append(("word", word.group(0), line))
                index = word.end()
            else:
                if char in self.OPENERS:
                    stack.append((char, line))
                elif char in closers:
                    if not stack or stack[-1][0] != closers[char]:
                        self.logger.error("Cannot parse %s at line %d: unbalanced bracket.", self._name(file), line)
                        raise self._unreadable(file, line)
                    stack.pop()
                tokens.append(("punct", char, line))
                index += 1
        if stack:
            self.logger.error("Cannot parse %s at line %d: unclosed bracket.", self._name(file), stack[0][1])
            raise self._unreadable(file, stack[0][1])
        return tokens

    def _is_key(self, tokens: List[Tuple[str, str, int]], index: int, depth: int) -> bool:
        """Say whether a token is the key of an entry of the ``rules`` object.

        Args:
            tokens (List[Tuple[str, str, int]]): The tokens of the file.
            index (int): The index of the token.
            depth (int): The depth of the token inside the ``rules`` object.

        Returns:
            bool: ``True`` if the token is a word or a string directly inside the object, followed by a colon.
        """
        if depth != 1 or tokens[index][0] not in ("word", "string") or tokens[index - 1][1] not in ("{", ","):
            self.logger.debug("Token %d is no rule key.", index)
            return False
        return index + 1 < len(tokens) and tokens[index + 1][:2] == ("punct", ":")

    def _severity(self, tokens: List[Tuple[str, str, int]], index: int) -> str:
        """Read the severity that starts at a token.

        Args:
            tokens (List[Tuple[str, str, int]]): The tokens of the file.
            index (int): The index of the first token of the value.

        Returns:
            str: ``warn`` or ``error``, or an empty string if the rule is off or the value unknown.
        """
        if index < len(tokens) and tokens[index][:2] == ("punct", "["):
            index += 1
        if index >= len(tokens):
            return ""
        kind, text, line = tokens[index]
        self.logger.debug("Read a severity at line %d.", line)
        if kind == "string":
            return self.STRING_SEVERITIES.get(text, "")
        if kind == "word":
            return self.NUMBER_SEVERITIES.get(text, "")
        return ""

    def _read_rules(self, tokens: List[Tuple[str, str, int]], start: int, found: List[Tuple[str, str, int]]) -> int:
        """Read the entries of one ``rules`` object.

        Args:
            tokens (List[Tuple[str, str, int]]): The tokens of the file.
            start (int): The index of the opening brace of the object.
            found (List[Tuple[str, str, int]]): The list the rules, severities and lines are added to.

        Returns:
            int: The index after the closing brace.
        """
        depth = 0
        index = start
        while index < len(tokens):
            kind, text, line = tokens[index]
            if kind == "punct" and text in self.OPENERS:
                depth += 1
            elif kind == "punct" and text in "}])":
                depth -= 1
                if depth == 0:
                    return index + 1
            elif self._is_key(tokens, index, depth):
                severity = self._severity(tokens, index + 2)
                if severity:
                    self.logger.debug("Found an ESLint rule at line %d.", line)
                    found.append((text, severity, line))
            index += 1
        return index

    ############################
    # Publicly Exposed Methods #
    ############################

    def accepts(self, name: str) -> bool:
        """Say whether this reader reads a file of this name.

        Args:
            name (str): The base name of a file.

        Returns:
            bool: ``True`` if the name matches ``eslint.config.*``.
        """
        return fnmatch.fnmatchcase(name, "eslint.config.*")

    def settings_of(self, file: Path) -> List[PackSetting]:
        """Read each rule that is a warning or an error, with the line of its key.

        Args:
            file (Path): The ESLint flat configuration file.

        Returns:
            List[PackSetting]: One setting per rule, in file order.

        Raises:
            SELanguagePackSettingsUnreadableError: If the file cannot be scanned.
        """
        tokens = self._tokens(file, "\n".join(self._lines(file)))
        found: List[Tuple[str, str, int]] = []
        index = 0
        while index + 2 < len(tokens):
            is_rules = tokens[index][0] in ("word", "string") and tokens[index][1] == "rules"
            if is_rules and tokens[index + 1][:2] == ("punct", ":") and tokens[index + 2][:2] == ("punct", "{"):
                index = self._read_rules(tokens, index + 2, found)
            else:
                index += 1
        settings: List[PackSetting] = []
        for rule, severity, line in found:
            shown = self._shown("rules", rule)
            settings.append(
                PackSetting(
                    statement=f"ESLint rule {shown} is set to {severity}.",
                    file=self._name(file),
                    line=line,
                    command=self.COMMAND,
                    key="rules" if shown != rule else f"rules.{rule}",
                    tool="eslint",
                )
            )
        self.logger.info("Read %d ESLint rules of %s.", len(settings), self._name(file))
        return settings
