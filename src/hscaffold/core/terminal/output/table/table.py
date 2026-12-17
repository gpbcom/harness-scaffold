from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple

# First-party imports
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.theme.enums import ThemeRole


class SummaryTable:
    """The summary shown before anything is written: every answer with its key and every group of files.

    Attributes:
        ANSWERS_TITLE (str): The heading of the answers.
        FILES_TITLE (str): The heading of the files to write.
        KEY_HEADERS (Tuple[str, str]): The headers of the answers table.
        FILE_HEADERS (Tuple[str, str]): The headers of the files table.
        console (TerminalConsole): The console that draws it.
        title (str): The title of the summary.
        answers (List[Tuple[str, str]]): The ``harness.yaml`` keys and their answers, in order.
        file_groups (List[Tuple[str, int]]): The groups of files and their counts, in order.
        logger (Logger): Logger of the summary.

    Notes:
        - It writes no file and asks nothing: confirming is the command's ``ConfirmPrompt``.
    """

    ANSWERS_TITLE: ClassVar[str] = "Answers"
    FILES_TITLE: ClassVar[str] = "Files to write"
    KEY_HEADERS: ClassVar[Tuple[str, str]] = ("Key", "Answer")
    FILE_HEADERS: ClassVar[Tuple[str, str]] = ("Group", "Files")

    def __init__(self, console: TerminalConsole, title: str, logger: Optional[Logger] = None) -> None:
        """Create an empty summary.

        Args:
            console (TerminalConsole): The console that draws it.
            title (str): The title of the summary.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.console = console
        self.title = title
        self.answers: List[Tuple[str, str]] = []
        self.file_groups: List[Tuple[str, int]] = []
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _count_label(self, count: int) -> str:
        """Write the number of files of a group.

        Args:
            count (int): The number of files.

        Returns:
            str: ``1 file`` or ``<n> files``.
        """
        return "1 file" if count == 1 else f"{count} files"

    ############################
    # Publicly Exposed Methods #
    ############################

    def answer(self, key: str, value: str) -> None:
        """Add one answer with its ``harness.yaml`` key.

        Args:
            key (str): The ``harness.yaml`` key.
            value (str): The answer.
        """
        self.answers.append((key, value))
        self.logger.debug("Added an answer, %d in all.", len(self.answers))

    def file_group(self, name: str, count: int) -> None:
        """Add one group of files to write.

        Args:
            name (str): The name of the group.
            count (int): The number of files of the group.
        """
        self.file_groups.append((name, count))
        self.logger.debug("Added a file group, %d in all.", len(self.file_groups))

    def show(self) -> None:
        """Draw the title, the answers and the files to write.

        Notes:
            - The console decides between a table and ``name: value`` lines.
        """
        self.console.text(self.title, ThemeRole.ACCENT)
        self.console.text(self.ANSWERS_TITLE, ThemeRole.ACCENT)
        self.console.table(self.answers, self.KEY_HEADERS)
        self.console.text(self.FILES_TITLE, ThemeRole.ACCENT)
        rows = [(name, self._count_label(count)) for name, count in self.file_groups]
        self.console.table(rows, self.FILE_HEADERS)
        self.logger.info("Showed %d answers and %d file groups.", len(self.answers), len(self.file_groups))
