from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from operator import itemgetter
from typing import ClassVar, Dict, List, Optional, Pattern, Set, Tuple

# First-party imports
from hscaffold.extension.pack.scanner import CodeItemScanner
from hscaffold.extension.pack.typescript.route.route import TypeScriptRouteScanner
from hscaffold.model.extension.pack.code.item.item import CodeItem
from hscaffold.model.extension.pack.enums import CodeItemKind


class TypeScriptCodeItemScanner(CodeItemScanner):
    """Find the classes, functions, routes and screens of a TypeScript or Vue source file.

    Attributes:
        KINDS (ClassVar[Tuple[CodeItemKind, ...]]): The kinds of the retro-specs, routes and screens.
        EXTENSIONS (ClassVar[Tuple[str, ...]]): The file extensions the scanner reads, lower case.
        OPENERS (ClassVar[Dict[str, str]]): Each closing bracket and the opening bracket it matches.
        REGEX_BEFORE (ClassVar[str]): The characters after which a ``/`` starts a regular expression literal.
        NAME (ClassVar[str]): The pattern of an identifier.
        CLASS_PATTERN (ClassVar[Pattern[str]]): A class declaration, on text whose literals are blanked.
        FUNCTION_PATTERN (ClassVar[Pattern[str]]): A named ``function`` declaration.
        VARIABLE_PATTERN (ClassVar[Pattern[str]]): A variable bound to an arrow function or a function expression.
        SCRIPT_PATTERN (ClassVar[Pattern[str]]): A ``<script>`` block of a Vue file.
        ROUTE_PATTERN (ClassVar[Pattern[str]]): The start of a ``path: '<route>'`` entry or a JSX ``path`` attribute.
        COMPONENT_PATTERN (ClassVar[Pattern[str]]): The start of a ``component`` or ``element`` entry or attribute.
        IMPORT_PATTERN (ClassVar[Pattern[str]]): A lazy ``() => import('<file>')`` component.
        ELEMENT_PATTERN (ClassVar[Pattern[str]]): A JSX element, optionally inside braces.
        TAG_PATTERN (ClassVar[Pattern[str]]): The start of a JSX tag.
        logger (Logger): The logger of the scanner.
        route_scanner (TypeScriptRouteScanner): The scanner of the file-system routes.

    Notes:
        - **No parser library is used**: a single pass blanks comments and the text of literals, then patterns match.
        - Only declarations outside every class body are reported, so methods are left out.
    """

    KINDS: ClassVar[Tuple[CodeItemKind, ...]] = (CodeItemKind.ROUTE, CodeItemKind.SCREEN)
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
    ROUTE_PATTERN: ClassVar[Pattern[str]] = re.compile(r"(?<![\w$.])path\s*(?P<sep>[:=])\s*(['\"`])")

    COMPONENT_PATTERN: ClassVar[Pattern[str]] = re.compile(r"(?<![\w$.])(?:component|element)\s*[:=]\s*")
    IMPORT_PATTERN: ClassVar[Pattern[str]] = re.compile(r"\(\s*\)\s*=>\s*import\(\s*(['\"`])([^'\"`]+)\1")
    ELEMENT_PATTERN: ClassVar[Pattern[str]] = re.compile(r"\{?\s*<(" + NAME + r")")
    TAG_PATTERN: ClassVar[Pattern[str]] = re.compile(r"<[A-Za-z_$][\w$.]*")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Store the logger.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.route_scanner = TypeScriptRouteScanner()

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

    def _entry_bounds(self, blanked: str, pairs: Dict[int, int], offset: int) -> Tuple[int, int]:
        """Find the extent of the router entry that holds a ``path`` key or attribute.

        Args:
            blanked (str): The blanked text.
            pairs (Dict[int, int]): The offset of each opening bracket with that of its closer.
            offset (int): The offset of the ``path`` key.

        Returns:
            Tuple[int, int]: The offset where the entry starts and that of its last character.
        """
        tag = None
        for tag in self.TAG_PATTERN.finditer(blanked, 0, offset):
            self.logger.debug("Tag %s opens before offset %d.", tag.group(0), offset)
        if tag is not None and not re.search(r"[>{};]", blanked[tag.end() : offset]):
            index = tag.end()
            while index < len(blanked):
                if index in pairs:
                    index = pairs[index] + 1
                    continue
                if blanked[index] == ">":
                    self.logger.debug("Router tag at offset %d ends at offset %d.", tag.start(), index)
                    return tag.start(), index
                index += 1
            return tag.start(), len(blanked) - 1
        openers = [start for start, end in pairs.items() if start < offset < end and blanked[start] == "{"]
        if openers:
            start = max(openers)
            self.logger.debug("Router entry at offset %d ends at offset %d.", start, pairs[start])
            return start, pairs[start]
        self.logger.debug("Path entry at offset %d has no enclosing object.", offset)
        return offset, offset

    def _component_of(self, text: str, blanked: str, pairs: Dict[int, int], bounds: Tuple[int, int]) -> Optional[str]:
        """Find the name of the component an entry shows.

        Args:
            text (str): The original text.
            blanked (str): The blanked text.
            pairs (Dict[int, int]): The offset of each opening bracket with that of its closer.
            bounds (Tuple[int, int]): The offset where the entry starts and that of its last character.

        Returns:
            Optional[str]: The component's name, or ``None`` if the entry shows none.
        """
        start, end = bounds
        nested = [(inner, close) for inner, close in pairs.items() if start < inner < close < end]
        for match in self.COMPONENT_PATTERN.finditer(blanked, start, end):
            if any(inner < match.start() < close for inner, close in nested):
                continue
            lazy = self.IMPORT_PATTERN.match(text, match.end())
            if lazy:
                name = lazy.group(2).replace("\\", "/").rsplit("/", 1)[-1]
                return name.rsplit(".", 1)[0] if "." in name else name
            element = self.ELEMENT_PATTERN.match(text, match.end())
            if element:
                return element.group(1)
            word = re.compile(self.NAME).match(text, match.end())
            if word:
                return word.group(0)
        self.logger.debug("Entry at offset %d shows no component.", start)
        return None

    def _routes(self, text: str, blanked: str, pairs: Dict[int, int], file: str) -> List[Tuple[int, CodeItem]]:
        """Match the ``path: '<route>'`` entries of a router file and the screens they show.

        Args:
            text (str): The original text.
            blanked (str): The blanked text.
            pairs (Dict[int, int]): The offset of each opening bracket with that of its closer.
            file (str): The POSIX path.

        Returns:
            List[Tuple[int, CodeItem]]: Each route, then its screen if new, with the offset of its entry.
        """
        found: List[Tuple[int, CodeItem]] = []
        screens: Set[str] = set()
        for match in self.ROUTE_PATTERN.finditer(blanked):
            close = blanked.find(match.group(2), match.end())
            route = text[match.end() : close] if close >= 0 else ""
            if not route.strip() or (match.group(2) == "`" and "${" in route):
                self.logger.debug("Skipped a path entry that is no plain route.")
                continue
            bounds = self._entry_bounds(blanked, pairs, match.start())
            if match.group("sep") == "=" and blanked[bounds[0]] != "<":
                self.logger.debug("Skipped an assignment of ``path``, which is no JSX attribute.")
                continue
            line = self._line_of(blanked, bounds[0])
            last = self._line_of(blanked, bounds[1])
            found.append(
                (bounds[0], CodeItem(kind=CodeItemKind.ROUTE, name=route, file=file, line=line, last_line=last))
            )
            component = self._component_of(text, blanked, pairs, bounds)
            if component is not None and component not in screens:
                screens.add(component)
                found.append(
                    (
                        bounds[0],
                        CodeItem(kind=CodeItemKind.SCREEN, name=component, file=file, line=line, last_line=last),
                    )
                )
        return found

    def _source_items(self, file: str, source: str) -> List[CodeItem]:
        """Read the items the source of a file declares.

        Args:
            file (str): The POSIX path.
            source (str): The text of the file.

        Returns:
            List[CodeItem]: The items in the order of the source, or one gap if the file cannot be parsed.
        """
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
            found.extend(self._routes(text, blanked, pairs, file))
        found.sort(key=itemgetter(0))
        self.logger.info("Found %d code items in %s.", len(found), file)
        return [item for _, item in found]

    ############################
    # Publicly Exposed Methods #
    ############################

    def items_of(self, path: str, source: str) -> List[CodeItem]:
        """Find the code items of one file.

        Args:
            path (str): The path of the file, relative to the project.
            source (str): The text of the file.

        Returns:
            List[CodeItem]: The classes, functions, routes and screens sorted by line, kind and name, each kept once.
                A file that cannot be read gives a gap, beside the route and the screen of its path if it is a page.

        Notes:
            - A file that cannot be parsed is reported as a gap and logged at ``WARNING``, never raised.
            - The method is a pure function of its arguments.
        """
        file = path.replace("\\", "/")
        items = dict.fromkeys(self._source_items(file, source) + self.route_scanner.items_of(file, source))
        self.logger.debug("Merged %d items of %s.", len(items), file)
        return sorted(items, key=lambda item: (item.line, item.kind.value, item.name))
