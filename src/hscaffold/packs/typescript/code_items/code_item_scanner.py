from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from operator import itemgetter
from typing import ClassVar, Dict, List, Optional, Pattern, Tuple

# First-party imports
from hscaffold.models.language_packs.code_items.code_item import CodeItem
from hscaffold.models.language_packs.enums import CodeItemKind


class TypeScriptCodeItemScanner:
    """Find the classes, functions and routes of a TypeScript or Vue source file.

    Attributes:
        EXTENSIONS (ClassVar[Tuple[str, ...]]): The file extensions the scanner reads, lower case.
        OPENERS (ClassVar[Dict[str, str]]): Each closing bracket and the opening bracket it matches.
        REGEX_BEFORE (ClassVar[str]): The characters after which a ``/`` starts a regular expression literal.
        NAME (ClassVar[str]): The pattern of an identifier.
        CLASS_PATTERN (ClassVar[Pattern[str]]): A class declaration, on text whose literals are blanked.
        FUNCTION_PATTERN (ClassVar[Pattern[str]]): A named ``function`` declaration.
        VARIABLE_PATTERN (ClassVar[Pattern[str]]): A variable bound to an arrow function or a function expression.
        SCRIPT_PATTERN (ClassVar[Pattern[str]]): A ``<script>`` block of a Vue file.
        ROUTE_PATTERN (ClassVar[Pattern[str]]): The start of a ``path: '<route>'`` object entry.
        logger (Logger): The logger of the scanner.

    Notes:
        - **No parser library is used**: a single pass blanks comments and the text of literals, then patterns match.
        - Only declarations outside every class body are reported, so methods are left out.
    """

    EXTENSIONS: ClassVar[Tuple[str, ...]] = (".ts", ".tsx", ".mts", ".cts", ".vue")
    OPENERS: ClassVar[Dict[str, str]] = {")": "(", "]": "[", "}": "{"}
    REGEX_BEFORE: ClassVar[str] = ",=:[(!&|?{};+-*%~^"
    NAME: ClassVar[str] = r"[A-Za-z_$][\w$]*"
    CLASS_PATTERN: ClassVar[Pattern[str]] = re.compile(r"(?<![\w$.])class\s+(" + NAME + r")")
    FUNCTION_PATTERN: ClassVar[Pattern[str]] = re.compile(r"(?<![\w$.])function\b\s*\*?\s*(" + NAME + r")")
    VARIABLE_PATTERN: ClassVar[Pattern[str]] = re.compile(
        r"(?<![\w$.])(?:const|let|var)\s+("
        + NAME
        + r")\s*(?::[^=;]+)?=\s*(?:async\s+)?(?:function\b|(?:<[^>]*>\s*)?"
        + r"(?:\((?:[^()]|\([^()]*\))*\)|[\w$]+)\s*(?::\s*[^=;]+?)?\s*=>)"
    )
    SCRIPT_PATTERN: ClassVar[Pattern[str]] = re.compile(r"<script\b[^>]*>(.*?)</script\s*>", re.DOTALL | re.IGNORECASE)
    ROUTE_PATTERN: ClassVar[Pattern[str]] = re.compile(r"(?<![\w$.])path\s*:\s*(['\"`])")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Store the logger.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _blank(self, out: List[str], text: str, start: int, end: int) -> None:
        """Replace the characters of a range by spaces, keeping the newlines.

        Args:
            out (List[str]): The characters of the blanked text, changed in place.
            text (str): The original text.
            start (int): The first offset to blank.
            end (int): The offset after the last one to blank.
        """
        for index in range(start, end):
            if text[index] != "\n":
                out[index] = " "

    def _string_end(self, text: str, start: int) -> int:
        """Find the closing quote of a string literal.

        Args:
            text (str): The original text.
            start (int): The offset of the opening quote.

        Returns:
            int: The offset of the closing quote, or -1 if the literal is not terminated.
        """
        quote = text[start]
        index = start + 1
        while index < len(text):
            char = text[index]
            if char == "\\":
                index += 2
                continue
            if char == quote:
                return index
            if char == "\n" and quote != "`":
                self.logger.debug("String opened at offset %d ends at a newline.", start)
                return -1
            index += 1
        self.logger.debug("String opened at offset %d never ends.", start)
        return -1

    def _regex_end(self, text: str, start: int) -> int:
        """Find the closing slash of a regular expression literal.

        Args:
            text (str): The original text.
            start (int): The offset of the opening slash.

        Returns:
            int: The offset of the closing slash, or -1 if no literal ends on this line.
        """
        index = start + 1
        in_class = False
        while index < len(text):
            char = text[index]
            if char == "\n":
                self.logger.debug("Slash at offset %d opens no regular expression.", start)
                return -1
            if char == "\\":
                index += 2
                continue
            if char == "[":
                in_class = True
            elif char == "]":
                in_class = False
            elif char == "/" and not in_class:
                return index
            index += 1
        return -1

    def _tokenize(self, text: str) -> Tuple[str, Dict[int, int], Optional[Tuple[str, int]]]:
        """Blank the comments and the text of literals, and match the brackets.

        Args:
            text (str): The source, with newline line endings.

        Returns:
            Tuple[str, Dict[int, int], Optional[Tuple[str, int]]]: The blanked text, the offset of each opening bracket
                with that of its closer, and the gap (its sentence and its line) if the text cannot be read.
        """
        self.logger.debug("Tokenizing %d characters.", len(text))
        out = list(text)
        stack: List[Tuple[str, int, int]] = []
        pairs: Dict[int, int] = {}
        line = 1
        previous = ""
        index = 0
        while index < len(text):
            char = text[index]
            pair = text[index : index + 2]
            if char == "\n":
                line += 1
                index += 1
                continue
            if pair == "//":
                end = text.find("\n", index)
                end = len(text) if end < 0 else end
                self._blank(out, text, index, end)
                index = end
                continue
            if pair == "/*":
                end = text.find("*/", index + 2)
                if end < 0:
                    return "".join(out), pairs, ("Unterminated block comment.", line)
                self._blank(out, text, index, end + 2)
                line += text.count("\n", index, end)
                index = end + 2
                continue
            if char in "'\"`":
                end = self._string_end(text, index)
                if end < 0:
                    return "".join(out), pairs, ("Unterminated string literal.", line)
                self._blank(out, text, index + 1, end)
                line += text.count("\n", index, end)
                previous = char
                index = end + 1
                continue
            if char == "/" and (not previous or previous in self.REGEX_BEFORE):
                end = self._regex_end(text, index)
                if end > 0:
                    self._blank(out, text, index + 1, end)
                    previous = "/"
                    index = end + 1
                    continue
            if char in "{([":
                stack.append((char, index, line))
            elif char in self.OPENERS:
                if not stack:
                    return "".join(out), pairs, (f"Unexpected closing {char!r}.", line)
                opener, offset, _ = stack.pop()
                if opener != self.OPENERS[char]:
                    return "".join(out), pairs, (f"Mismatched {opener!r} and {char!r}.", line)
                pairs[offset] = index
            if not char.isspace():
                previous = char
            index += 1
        if stack:
            opener, _, opened = stack[-1]
            return "".join(out), pairs, (f"Unclosed {opener!r}.", opened)
        return "".join(out), pairs, None

    def _script_text(self, text: str) -> str:
        """Keep only the script blocks of a Vue file, at their own offsets.

        Args:
            text (str): The Vue file.

        Returns:
            str: The text with everything outside the ``<script>`` contents replaced by spaces.
        """
        out = [char if char == "\n" else " " for char in text]
        self.logger.debug("Reading the script blocks of a Vue file.")
        for match in self.SCRIPT_PATTERN.finditer(text):
            out[match.start(1) : match.end(1)] = list(match.group(1))
        return "".join(out)

    def _is_router_file(self, file: str) -> bool:
        """Tell whether the routes of a file are read.

        Args:
            file (str): The POSIX path.

        Returns:
            bool: True if the path has a ``router`` segment or its name starts with ``router``.
        """
        parts = file.lower().split("/")
        self.logger.debug("Checking whether %s is a router file.", file)
        return "router" in parts[:-1] or parts[-1].startswith("router")

    def _line_of(self, text: str, offset: int) -> int:
        """Give the 1-based line of an offset.

        Args:
            text (str): The text.
            offset (int): The offset in the text.

        Returns:
            int: The line number.
        """
        return text.count("\n", 0, offset) + 1

    def _class_ranges(self, blanked: str, pairs: Dict[int, int]) -> List[Tuple[int, int]]:
        """Find the offsets of every class body.

        Args:
            blanked (str): The blanked text.
            pairs (Dict[int, int]): The offset of each opening bracket with that of its closer.

        Returns:
            List[Tuple[int, int]]: The offset of the opening brace and of the closing brace of each class body.
        """
        ranges: List[Tuple[int, int]] = []
        self.logger.debug("Looking for class bodies.")
        for match in self.CLASS_PATTERN.finditer(blanked):
            opener = blanked.find("{", match.end())
            if opener in pairs:
                ranges.append((opener, pairs[opener]))
        return ranges

    def _declarations(self, blanked: str, pairs: Dict[int, int], file: str) -> List[Tuple[int, CodeItem]]:
        """Match the classes and functions outside every class body.

        Args:
            blanked (str): The blanked text.
            pairs (Dict[int, int]): The offset of each opening bracket with that of its closer.
            file (str): The POSIX path.

        Returns:
            List[Tuple[int, CodeItem]]: Each item with the offset of its name.
        """
        ranges = self._class_ranges(blanked, pairs)
        found: List[Tuple[int, CodeItem]] = []
        patterns = (
            (self.CLASS_PATTERN, CodeItemKind.CLASS),
            (self.FUNCTION_PATTERN, CodeItemKind.FUNCTION),
            (self.VARIABLE_PATTERN, CodeItemKind.FUNCTION),
        )
        for pattern, kind in patterns:
            for match in pattern.finditer(blanked):
                offset = match.start(1)
                if any(start < offset < end for start, end in ranges):
                    self.logger.debug("Skipped %s inside a class body.", match.group(1))
                    continue
                before = blanked[: match.start()].rstrip()
                if pattern is self.FUNCTION_PATTERN and before[-1:] != "" and before[-1] in "=(,:?&|!":
                    self.logger.debug("Skipped the function expression %s.", match.group(1))
                    continue
                line = self._line_of(blanked, offset)
                found.append((offset, CodeItem(kind=kind, name=match.group(1), file=file, line=line)))
        return found

    def _routes(self, text: str, blanked: str, file: str) -> List[Tuple[int, CodeItem]]:
        """Match the ``path: '<route>'`` entries of a router file.

        Args:
            text (str): The original text.
            blanked (str): The blanked text.
            file (str): The POSIX path.

        Returns:
            List[Tuple[int, CodeItem]]: Each route with the offset of its entry.
        """
        found: List[Tuple[int, CodeItem]] = []
        for match in self.ROUTE_PATTERN.finditer(blanked):
            close = blanked.find(match.group(1), match.end())
            route = text[match.end() : close] if close >= 0 else ""
            if not route.strip() or (match.group(1) == "`" and "${" in route):
                self.logger.debug("Skipped a path entry that is no plain route.")
                continue
            line = self._line_of(blanked, match.start())
            found.append((match.start(), CodeItem(kind=CodeItemKind.ROUTE, name=route, file=file, line=line)))
        return found

    ############################
    # Publicly Exposed Methods #
    ############################

    def items_of(self, path: str, source: str) -> List[CodeItem]:
        """Find the code items of one file.

        Args:
            path (str): The path of the file, relative to the project.
            source (str): The text of the file.

        Returns:
            List[CodeItem]: The classes, functions and routes sorted by place, or one gap if the file cannot be read.

        Notes:
            - A file that cannot be parsed is reported as a gap and logged at ``WARNING``, never raised.
            - The method is a pure function of its arguments.
        """
        file = path.replace("\\", "/")
        if not file.lower().endswith(self.EXTENSIONS):
            self.logger.debug("Skipped %s, which is no TypeScript file.", file)
            return []
        text = source.replace("\r\n", "\n")
        if file.lower().endswith(".vue"):
            text = self._script_text(text)
        blanked, pairs, gap = self._tokenize(text)
        if gap is not None:
            self.logger.warning("Cannot parse %s at line %d: %s", file, gap[1], gap[0])
            return [CodeItem(kind=CodeItemKind.GAP, name=gap[0], file=file, line=gap[1])]
        found = self._declarations(blanked, pairs, file)
        if self._is_router_file(file):
            found.extend(self._routes(text, blanked, file))
        found.sort(key=itemgetter(0))
        self.logger.info("Found %d code items in %s.", len(found), file)
        return [item for _, item in found]
