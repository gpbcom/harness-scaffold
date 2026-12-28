from __future__ import annotations

# Standard library imports
import re
from pathlib import Path
from typing import ClassVar, List, Tuple


class OutputMask:
    """Replace the volatile parts of a command's output, so that a page and a run compare.

    Attributes:
        PROJECT (str): What stands for the project folder.
        HOME (str): What stands for the home folder.
        VERSION (str): What stands for the installed version.
        TIME (str): What stands for a date-time or a clock time.
        DATE (str): What stands for a date.
        DURATION (str): What stands for a duration.
        LOG_RECORD (re.Pattern[str]): What a log record of ``conf/logger.yaml`` puts before its message.
        DATE_TIME (re.Pattern[str]): An ISO date-time.
        DAY (re.Pattern[str]): A date written YYYY-MM-DD.
        CLOCK (re.Pattern[str]): A clock time.
        SPAN (re.Pattern[str]): A number and a unit of time.
    """

    PROJECT: ClassVar[str] = "<project>"
    HOME: ClassVar[str] = "<home>"
    VERSION: ClassVar[str] = "<version>"
    TIME: ClassVar[str] = "<time>"
    DATE: ClassVar[str] = "<date>"
    DURATION: ClassVar[str] = "<duration>"
    LOG_RECORD: ClassVar[re.Pattern[str]] = re.compile(
        r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3} - (DEBUG|INFO|WARNING|ERROR|CRITICAL) - \S+"
        r" - [^\n]*?:\d+ - [^\n]*?:\d+ - [^\n]*?:\d+ - \S+ - ",
        re.MULTILINE,
    )
    DATE_TIME: ClassVar[re.Pattern[str]] = re.compile(
        r"(?<!\d)\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?:Z|[+-]\d{2}:?\d{2})?(?!\d)"
    )
    DAY: ClassVar[re.Pattern[str]] = re.compile(r"(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)")
    CLOCK: ClassVar[re.Pattern[str]] = re.compile(r"(?<![\d:.])\d{1,2}:\d{2}(?::\d{2}(?:\.\d+)?)?(?![\d:])")
    SPAN: ClassVar[re.Pattern[str]] = re.compile(r"(?<![\w.])\d+(?:\.\d+)? ?(?:ms|min|s|h)\b")

    def __init__(self, project: Path, home: Path, version: str) -> None:
        self.project = project
        self.home = home
        self.version = version

    ############################
    # Internal Helpers Methods #
    ############################

    def _folders(self) -> List[Tuple[str, str]]:
        """Return every written form of the two folders with its placeholder, the longest first."""
        forms = {
            form: placeholder
            for folder, placeholder in ((self.project, self.PROJECT), (self.home, self.HOME))
            for path in (folder, folder.resolve())
            for form in (str(path), path.as_posix())
        }
        return sorted(forms.items(), key=lambda item: len(item[0]), reverse=True)

    ############################
    # Publicly Exposed Methods #
    ############################

    def mask(self, text: str) -> str:
        """Return the text with its volatile parts replaced; masking it again changes nothing."""
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        text = self.LOG_RECORD.sub(r"\1 ", text)
        for form, placeholder in self._folders():
            text = text.replace(form, placeholder)
        rooted = rf"(?:{re.escape(self.PROJECT)}|{re.escape(self.HOME)})\S*"
        text = re.sub(rooted, lambda found: found.group().replace("\\", "/"), text)
        if self.version:
            text = text.replace(self.version, self.VERSION)
        for pattern, placeholder in (
            (self.DATE_TIME, self.TIME),
            (self.DAY, self.DATE),
            (self.CLOCK, self.TIME),
            (self.SPAN, self.DURATION),
        ):
            text = pattern.sub(placeholder, text)
        return "\n".join(line.rstrip() for line in text.split("\n")).strip("\n")
