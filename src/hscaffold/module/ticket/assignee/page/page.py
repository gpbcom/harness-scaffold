from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.module.ticket.assignee.exception import SETicketAssigneePageMissing


class TicketAssigneePage:
    """The assignee line of the ``TICKET.md`` of one ticket.

    Attributes:
        FILE_NAME (ClassVar[str]): The name of the page in the ticket's folder.
        PREFIX (ClassVar[str]): The start of the assignee line, before the login.
        STATUS_PREFIX (ClassVar[str]): The start of the status line, after which the assignee line is inserted.
        folder (Path): The ticket's folder.
        logger (Logger): The logger of the page.
    """

    FILE_NAME: ClassVar[str] = "TICKET.md"
    PREFIX: ClassVar[str] = "**Assignee:** @"
    STATUS_PREFIX: ClassVar[str] = "**Status:**"

    def __init__(self, folder: Path, logger: Optional[Logger] = None) -> None:
        """Keep the ticket's folder.

        Args:
            folder (Path): The ticket's folder.
            logger (Optional[Logger]): The logger of the page, the module's own by default.
        """
        self.folder = folder
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _lines(self) -> List[str]:
        """Read the lines of the page.

        Returns:
            List[str]: The lines without their ends, and a last empty one when the page ends with a line end.
        """
        self.logger.debug("Reading the page of the ticket folder %s.", self.folder)
        return (self.folder / self.FILE_NAME).read_text(encoding="utf-8").split("\n")

    def _position(self, lines: List[str], prefix: str) -> Optional[int]:
        """Find the first line starting with a prefix.

        Args:
            lines (List[str]): The lines of the page.
            prefix (str): The start of the wanted line.

        Returns:
            Optional[int]: The index of the line, or None when no line starts with the prefix.
        """
        position = next((index for index, line in enumerate(lines) if line.startswith(prefix)), None)
        self.logger.debug("The first line starting with %s is at index %s.", prefix, position)
        return position

    def _insert(self, lines: List[str], line: str) -> None:
        """Insert a paragraph of one line after the status line, or else after the first line.

        Args:
            lines (List[str]): The lines of the page, changed in place.
            line (str): The line to insert.
        """
        status = self._position(lines, self.STATUS_PREFIX)
        after = 1 if status is None else status + 1
        paragraph = ["", line]
        if after < len(lines) and lines[after]:
            paragraph.append("")
        lines[after:after] = paragraph
        self.logger.debug("Inserted the assignee line after line %d.", after)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self) -> Optional[str]:
        """Read the login of the assignee.

        Returns:
            Optional[str]: The login without its ``@``, or None when the page or the line is missing.
        """
        if not (self.folder / self.FILE_NAME).is_file():
            self.logger.debug("The ticket folder %s has no page.", self.folder)
            return None
        lines = self._lines()
        position = self._position(lines, self.PREFIX)
        if position is None:
            self.logger.debug("The page of the ticket folder %s has no assignee.", self.folder)
            return None
        return lines[position][len(self.PREFIX) :].strip() or None

    def write(self, login: str) -> bool:
        """Write the assignee line of the page.

        Args:
            login (str): The login of the assignee, with or without a leading ``@``.

        Returns:
            bool: True when the page changed, False when it already held that login.

        Raises:
            SETicketAssigneePageMissing: When the ticket's folder has no page.
        """
        path = self.folder / self.FILE_NAME
        if not path.is_file():
            self.logger.error("The ticket folder %s has no page to hold its assignee.", self.folder)
            raise SETicketAssigneePageMissing(
                f"The ticket folder {self.folder} has no {self.FILE_NAME}.",
                "Plan the ticket first, then claim it again.",
            )
        name = login.removeprefix("@")
        if self.read() == name:
            self.logger.debug("The page of the ticket folder %s already holds the assignee.", self.folder)
            return False
        lines = self._lines()
        position = self._position(lines, self.PREFIX)
        if position is None:
            self._insert(lines, self.PREFIX + name)
        else:
            lines[position] = self.PREFIX + name
        path.write_text("\n".join(lines), encoding="utf-8", newline="\n")
        self.logger.info("Wrote the assignee of the ticket folder %s.", self.folder)
        return True
