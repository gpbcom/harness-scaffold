from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Optional, Pattern, Set, Tuple

# First-party imports
from hscaffold.model.module.ticket.done.failure.failure import DoneFailure


class ToolOutput:
    """The failures a tool reports in its output, read from the forms tools share (UC-F5-05).

    Attributes:
        FAILURES_MAX (ClassVar[int]): The most failures one output gives.
        NOTHING_PRINTED (ClassVar[str]): The message when the output holds nothing.
        SKIPPED_FOLDERS (ClassVar[FrozenSet[str]]): The folders whose files are never reported.
        ANSI (ClassVar[Pattern[str]]): The ANSI escape codes.
        RUFF_ARROW (ClassVar[Pattern[str]]): ``--> path:line:column``, the message being the line before.
        PARENTHESIS (ClassVar[Pattern[str]]): ``path(line,column): message``.
        COLON (ClassVar[Pattern[str]]): ``path:line[:column]`` with an optional message.
        ITEM (ClassVar[Pattern[str]]): An indented ``line:column  message``, under a line holding only a path.
        FAILED (ClassVar[Pattern[str]]): ``FAILED path::test - message``.
        FAIL (ClassVar[Pattern[str]]): ``FAIL  path > test``.
        logger (Logger): The logger of the reader.

    Notes:
        - **The result never decides a verdict**: it only explains a failed exit code.
        - The output is never logged.
    """

    FAILURES_MAX: ClassVar[int] = 10
    NOTHING_PRINTED: ClassVar[str] = "The command failed and printed nothing."
    SKIPPED_FOLDERS: ClassVar[FrozenSet[str]] = frozenset({"node_modules", ".venv", "site-packages"})
    ANSI: ClassVar[Pattern[str]] = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]")
    RUFF_ARROW: ClassVar[Pattern[str]] = re.compile(r"^\s*-->\s+(?P<path>.+?):(?P<line>\d+):\d+\s*$")
    PARENTHESIS: ClassVar[Pattern[str]] = re.compile(r"^\s*(?P<path>.+?)\((?P<line>\d+),\d+\):\s*(?P<message>.*)$")
    COLON: ClassVar[Pattern[str]] = re.compile(
        r"^\s*(?:\N{HEAVY RIGHT-POINTING ANGLE QUOTATION MARK ORNAMENT}\s+)?"
        r"(?P<path>.+?):(?P<line>\d+)(?::\d+)?(?:\s*[:-]\s*(?P<message>.*)|\s*)$"
    )
    ITEM: ClassVar[Pattern[str]] = re.compile(r"^\s+(?P<line>\d+):\d+\s+(?P<message>\S.*)$")
    FAILED: ClassVar[Pattern[str]] = re.compile(
        r"^\s*FAILED\s+(?P<path>.+?)::(?P<test>\S+)(?:\s+-\s+(?P<message>.*))?$"
    )
    FAIL: ClassVar[Pattern[str]] = re.compile(r"^\s*FAIL\s+(?P<path>.+?)\s+>\s+(?P<message>.*)$")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _relative(self, text: str, folder: Path, tree: Path) -> Optional[str]:
        """Resolve a reported path to a file of the tree.

        Args:
            text (str): The path as the tool printed it.
            folder (Path): The folder the command ran in.
            tree (Path): The tree.

        Returns:
            Optional[str]: The POSIX path relative to the tree, or ``None`` when it does not count.
        """
        candidate = Path(text.strip().replace("\\", "/"))
        if not candidate.is_absolute():
            candidate = folder / candidate
        try:
            relative = candidate.resolve().relative_to(tree.resolve())
        except (ValueError, OSError):
            self.logger.debug("A reported path is outside the tree.")
            return None
        if not candidate.resolve().is_file():
            self.logger.debug("A reported path is no file of the tree.")
            return None
        if any(part in type(self).SKIPPED_FOLDERS for part in relative.parts):
            self.logger.debug("A reported path is in a skipped folder.")
            return None
        return relative.as_posix()

    def _line_number(self, text: str) -> Optional[int]:
        """Read a reported line number.

        Args:
            text (str): The digits the tool printed.

        Returns:
            Optional[int]: The number, or ``None`` when it is below ``DoneFailure.LINE_MIN``.
        """
        number = int(text)
        if number < DoneFailure.LINE_MIN:
            self.logger.debug("A reported line number is below the minimum.")
            return None
        return number

    def _message(self, message: Optional[str], line: str) -> str:
        """Choose the message of a failure.

        Args:
            message (Optional[str]): The message the form holds, if any.
            line (str): The whole line, used when the message is empty.

        Returns:
            str: A non-empty message.
        """
        if message and message.strip():
            return message.strip()
        self.logger.debug("The form holds no message, the whole line is used.")
        return line.strip()

    def _located(
        self, line: str, previous: str, current: Optional[str], folder: Path, tree: Path
    ) -> Optional[Tuple[str, Optional[int], str]]:
        """Read one line with each form in turn.

        Args:
            line (str): The line, without ANSI codes.
            previous (str): The last non-empty line before it.
            current (Optional[str]): The file of a path-only line above, for the indented items.
            folder (Path): The folder the command ran in.
            tree (Path): The tree.

        Returns:
            Optional[Tuple[str, Optional[int], str]]: The file, line and message, or ``None``.
        """
        cls = type(self)
        self.logger.debug("Reading one line of %d characters.", len(line))
        arrow = cls.RUFF_ARROW.match(line)
        if arrow:
            found = self._relative(arrow.group("path"), folder, tree)
            return (found, self._line_number(arrow.group("line")), self._message(previous, line)) if found else None
        item = cls.ITEM.match(line)
        if item and current:
            return current, self._line_number(item.group("line")), self._message(item.group("message"), line)
        for pattern in (cls.PARENTHESIS, cls.COLON):
            match = pattern.match(line)
            if match:
                found = self._relative(match.group("path"), folder, tree)
                if found:
                    return found, self._line_number(match.group("line")), self._message(match.group("message"), line)
        for pattern in (cls.FAILED, cls.FAIL):
            match = pattern.match(line)
            if match:
                found = self._relative(match.group("path"), folder, tree)
                if found:
                    fallback = match.groupdict().get("test") or line
                    return found, None, self._message(match.group("message"), fallback)
        return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def failures(self, output: str, folder: Path, tree: Path) -> List[DoneFailure]:
        """Read the first failures of the output of a command.

        Args:
            output (str): What the command printed.
            folder (Path): The folder the command ran in, a folder of ``tree``.
            tree (Path): The tree the files are relative to.

        Returns:
            List[DoneFailure]: At most ``FAILURES_MAX`` failures, never empty.
        """
        lines = [type(self).ANSI.sub("", raw) for raw in output.splitlines()]
        found: List[DoneFailure] = []
        seen: Set[Tuple[str, Optional[int]]] = set()
        previous = ""
        current: Optional[str] = None
        for line in lines:
            if len(found) >= type(self).FAILURES_MAX:
                break
            if line.strip() and not line[0].isspace():
                current = self._relative(line, folder, tree)
            located = self._located(line, previous, current, folder, tree)
            if line.strip():
                previous = line.strip()
            if located is None or (located[0], located[1]) in seen:
                continue
            seen.add((located[0], located[1]))
            found.append(DoneFailure(file=located[0], line=located[1], message=located[2]))
        if not found:
            last = next((line.strip() for line in reversed(lines) if line.strip()), type(self).NOTHING_PRINTED)
            found.append(DoneFailure(message=last))
        self.logger.debug("Read %d failures from %d lines.", len(found), len(lines))
        return found
