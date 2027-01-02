from __future__ import annotations

# Standard library imports
import re
from abc import ABC
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.core.instruction.setting.setting import SettingReader
from hscaffold.model.extension.adapter.ai.instruction.enums import InstructionKind
from hscaffold.model.extension.adapter.ai.instruction.include.include import InstructionInclude
from hscaffold.model.extension.adapter.ai.instruction.instruction import ToolInstruction


class InstructionReader(ABC):
    """The reading of one AI coding tool's instruction files, shared by every adapter (D36).

    Attributes:
        TOOL_ID (ClassVar[str]): The id of the adapter, set by each subclass.
        FILE_SUFFIXES (ClassVar[Tuple[str, ...]]): The lower-case suffixes of the files a folder is expanded to.
        AT_INCLUDE_PATTERN (ClassVar[str]): The regular expression of an ``@path`` include, with one group.
        INCLUDE_PATTERN (ClassVar[Optional[str]]): The include pattern of the tool, ``None`` for a tool with none.
        DIRECTIVE_WORDS (ClassVar[Tuple[str, ...]]): The words and phrases that make a paragraph a rule.
        ENFORCER_PATTERNS (ClassVar[Tuple[str, ...]]): The regular expressions an inline code span fully matches
            when it names an enforcer.
        BULLET_PATTERN (ClassVar[str]): The regular expression of a bullet or a numbered item, one group.
        COMMENT_START (ClassVar[str]): The opening of an HTML comment.
        COMMENT_END (ClassVar[str]): The closing of an HTML comment.
        TRAILING_PUNCTUATION (ClassVar[str]): The characters removed from the end of an include target.
        FENCE_MARKERS (ClassVar[Tuple[str, ...]]): The openings of a fenced code block.
        ENFORCER_INDEX_NAMES (ClassVar[Tuple[str, ...]]): The names of the files that index the enforcers of the rules.
        logger (Logger): Logger of the reader.

    Notes:
        - **The reader opens no file and writes none**: it lists paths and splits text it is given.
        - None of its methods raises.
        - It never logs the text of an instruction.
    """

    TOOL_ID: ClassVar[str]
    FILE_SUFFIXES: ClassVar[Tuple[str, ...]] = (".md",)
    AT_INCLUDE_PATTERN: ClassVar[str] = r"(?:^|(?<=\s))@([^\s`]+)"
    INCLUDE_PATTERN: ClassVar[Optional[str]] = None
    DIRECTIVE_WORDS: ClassVar[Tuple[str, ...]] = (
        "always",
        "avoid",
        "do not",
        "don't",
        "must",
        "never",
        "only",
        "prefer",
        "should",
    )
    ENFORCER_PATTERNS: ClassVar[Tuple[str, ...]] = (
        r"(?:\./)?(?:(?!\.\.?/)[\w.\-]+/)*(?:scripts?|bin|tools|hooks)/(?:(?!\.\.?/)[\w.\-]+/)*[\w.\-]+"
        r"\.(?:py|sh|bash|js|mjs|ts|ps1)",
        r"(?:tests?|e2e)(?:/(?!\.\.?(?:/|$))[\w.\-]+)*/?",
        r"\.husky/[\w.\-/]+",
        r"\.git/hooks/[\w.\-/]+",
        r"\.claude/hooks/[\w.\-/]+",
        r"\.pre-commit-config\.yaml",
        r"lefthook\.yml",
        r"\.github/workflows/[\w.\-]+\.ya?ml",
        r"\.gitlab-ci\.yml",
        r"bitbucket-pipelines\.yml",
        r"\.circleci/config\.yml",
    )
    BULLET_PATTERN: ClassVar[str] = r"^\s*(?:[-*+]|\d+[.)]) (.*)$"
    COMMENT_START: ClassVar[str] = "<!--"
    COMMENT_END: ClassVar[str] = "-->"
    TRAILING_PUNCTUATION: ClassVar[str] = ".,;:)"
    FENCE_MARKERS: ClassVar[Tuple[str, ...]] = ("```", "~~~")
    ENFORCER_INDEX_NAMES: ClassVar[Tuple[str, ...]] = ("enforcement.json",)

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, the module's own when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _lines(self, text: str) -> List[str]:
        """Normalise the text and cut it into lines.

        Args:
            text (str): The raw text of a file.

        Returns:
            List[str]: The lines, without a byte-order mark and with a line feed as the only line end.
        """
        return text.removeprefix("\ufeff").replace("\r\n", "\n").replace("\r", "\n").split("\n")

    def _fence_at(self, line: str) -> Optional[str]:
        """Give the fence a line opens.

        Args:
            line (str): One line.

        Returns:
            Optional[str]: The fence marker, ``None`` when the line opens no fenced block.
        """
        stripped = line.strip()
        for marker in self.FENCE_MARKERS:
            if stripped.startswith(marker):
                self.logger.debug("A fence opens.")
                return marker
        return None

    def _front_matter_end(self, lines: List[str]) -> int:
        """Find the first line after the front matter.

        Args:
            lines (List[str]): The lines of the file.

        Returns:
            int: The index of the first line after the front matter, ``0`` when there is none.
        """
        if not lines or lines[0].rstrip() != "---":
            return 0
        for index in range(1, len(lines)):
            if lines[index].rstrip() == "---":
                self.logger.debug("Skipped %d lines of front matter.", index + 1)
                return index + 1
        return 0

    def _is_directive(self, text: str) -> bool:
        """Tell whether a text holds a directive word or phrase.

        Args:
            text (str): The text of a paragraph.

        Returns:
            bool: ``True`` when one of ``DIRECTIVE_WORDS`` is in it as a whole word or phrase.
        """
        return (
            re.search(rf"(?<!\w)(?:{'|'.join(map(re.escape, self.DIRECTIVE_WORDS))})(?!\w)", text.lower()) is not None
        )

    def _only_includes(self, line: str) -> bool:
        """Tell whether a line holds only includes and spaces.

        Args:
            line (str): One line.

        Returns:
            bool: ``True`` when every token of the line is an include.
        """
        return bool(line.split()) and all(self.includes(token) for token in line.split())

    def _emit(
        self, path: str, span: Tuple[int, int], parts: List[str], is_bullet: bool, found: List[ToolInstruction]
    ) -> None:
        """Turn the pending lines into an instruction, when they hold any text.

        Args:
            path (str): The path of the file.
            span (Tuple[int, int]): The first and last line numbers.
            parts (List[str]): The lines of the instruction, without their marker.
            is_bullet (bool): Whether the instruction is a list item.
            found (List[ToolInstruction]): The instructions found so far, extended in place.
        """
        text = re.sub(r"\s+", " ", " ".join(parts)).strip()
        if not text:
            self.logger.debug("Dropped an empty instruction at line %d.", span[0])
            return
        is_rule = is_bullet or self._is_directive(text)
        found.append(
            ToolInstruction(
                path=path,
                read_by=self.TOOL_ID,
                kind=InstructionKind.RULE if is_rule else InstructionKind.CONTEXT,
                line_start=span[0],
                line_end=span[1],
                text=text,
                enforcers=self.enforcers(text),
            )
        )

    ############################
    # Publicly Exposed Methods #
    ############################

    def files(self, root: Path, found: Sequence[Path]) -> List[Path]:
        """List the instruction files among the paths a tool says it reads.

        Args:
            root (Path): The project root, which a relative path is taken from.
            found (Sequence[Path]): The files and folders of the tool.

        Returns:
            List[Path]: The existing files in order, a folder replaced by its files of ``FILE_SUFFIXES`` at any
                depth sorted by relative POSIX path, a missing path dropped, each path once.
        """
        kept: List[Path] = []
        for item in found:
            path = item if item.is_absolute() else root / item
            if path.is_file():
                kept.append(path)
            elif path.is_dir():
                inside = [p for p in path.rglob("*") if p.is_file() and p.suffix.lower() in self.FILE_SUFFIXES]
                kept.extend(sorted(inside, key=lambda p: p.relative_to(path).as_posix()))
            else:
                self.logger.debug("Dropped a missing instruction path of %s.", self.TOOL_ID)
        unique = list(dict.fromkeys(kept))
        self.logger.debug("Listed %d instruction files of %s.", len(unique), self.TOOL_ID)
        return unique

    def split(self, path: str, text: str) -> List[ToolInstruction]:
        """Split the text of an instruction file into instructions.

        Args:
            path (str): The path of the file, relative to the project root.
            text (str): The text of the file.

        Returns:
            List[ToolInstruction]: The instructions in order, with their lines, kind and enforcers.
        """
        lines = self._lines(text)
        found: List[ToolInstruction] = []
        start = end = 0
        parts: List[str] = []
        is_bullet = False
        fence: Optional[str] = None
        in_comment = False
        first = self._front_matter_end(lines)
        for index in range(first, len(lines)):
            number = index + 1
            line = lines[index]
            if fence is not None:
                if line.strip().startswith(fence):
                    fence = None
                continue
            if in_comment:
                if self.COMMENT_END not in line:
                    continue
                line = line.split(self.COMMENT_END, 1)[1]
                in_comment = False
            else:
                opened = self._fence_at(line)
                if opened is not None:
                    self._emit(path, (start, end), parts, is_bullet, found)
                    parts, fence = [], opened
                    continue
            line = re.sub(r"<!--.*?-->", "", line)
            if self.COMMENT_START in line:
                line = line.split(self.COMMENT_START, 1)[0]
                in_comment = True
            stripped = line.strip()
            bullet = re.match(self.BULLET_PATTERN, line)
            if not stripped or stripped.startswith(("#", "|")) or self._only_includes(stripped):
                self._emit(path, (start, end), parts, is_bullet, found)
                parts = []
            elif bullet:
                self._emit(path, (start, end), parts, is_bullet, found)
                start = end = number
                parts, is_bullet = [bullet.group(1)], True
            elif parts and (not is_bullet or line[0] in " \t"):
                parts.append(stripped)
                end = number
            else:
                self._emit(path, (start, end), parts, is_bullet, found)
                start = end = number
                parts, is_bullet = [stripped], False
        self._emit(path, (start, end), parts, is_bullet, found)
        self.logger.debug("Split %s into %d instructions.", path, len(found))
        return found

    def includes(self, text: str) -> List[InstructionInclude]:
        """Find the includes of a text, outside code.

        Args:
            text (str): The text of a file.

        Returns:
            List[InstructionInclude]: One include per ``@target`` in line order, none when the tool has no include
                pattern.
        """
        if self.INCLUDE_PATTERN is None:
            return []
        found: List[InstructionInclude] = []
        fence: Optional[str] = None
        for index, line in enumerate(self._lines(text)):
            if fence is not None:
                if line.strip().startswith(fence):
                    fence = None
                continue
            fence = self._fence_at(line)
            if fence is not None:
                continue
            for match in re.finditer(self.INCLUDE_PATTERN, re.sub(r"`[^`]*`", " ", line)):
                target = match.group(1).rstrip(self.TRAILING_PUNCTUATION)
                if "." in target or "/" in target:
                    found.append(InstructionInclude(line=index + 1, target=target))
        self.logger.debug("Found %d includes of %s.", len(found), self.TOOL_ID)
        return found

    def enforcers(self, text: str) -> List[str]:
        """Find the enforcers an instruction names in inline code spans.

        Args:
            text (str): The text of an instruction.

        Returns:
            List[str]: The stripped code spans that fully match an enforcer pattern, each once, in order.
        """
        found: List[str] = []
        for span in re.findall(r"`([^`]+)`", text):
            content = span.strip()
            if content not in found and any(re.fullmatch(pattern, content) for pattern in self.ENFORCER_PATTERNS):
                found.append(content)
        self.logger.debug("Found %d enforcers.", len(found))
        return found

    def setting_reader(self) -> Optional[SettingReader]:
        """Give the reader of the tool's settings and hook files.

        Returns:
            Optional[SettingReader]: ``None``, for a tool whose settings are not read.
        """
        return None
