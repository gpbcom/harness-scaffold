from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence


class StartPublication:
    """Write and read the published record of a ticket's areas and plan files.

    Attributes:
        MARKER (ClassVar[str]): The first line of a record, naming its ticket.
        HEADING (ClassVar[str]): The sentence above the paths of a record.
        PATH_LINE (ClassVar[str]): The line of one area or plan file.
        logger (Logger): The logger of the class.
    """

    MARKER: ClassVar[str] = "<!-- hscaffold-start: {ticket} -->"
    HEADING: ClassVar[str] = "The areas and plan files of {ticket}, published by its start rule:"
    PATH_LINE: ClassVar[str] = "- `{path}`"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the writer and reader of records.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _path(self, line: str) -> Optional[str]:
        """Read the path of one line of a record.

        Args:
            line (str): The line.

        Returns:
            Optional[str]: The path, or ``None`` when the line is no path line.
        """
        prefix, suffix = self.PATH_LINE.split("{path}")
        text = line.rstrip()
        path = text[len(prefix) : -len(suffix)]
        if not path or self.PATH_LINE.format(path=path) != text:
            self.logger.debug("A line of the record holds no path.")
            return None
        return path

    ############################
    # Publicly Exposed Methods #
    ############################

    def body(self, ticket_id: str, paths: Sequence[str]) -> str:
        """Write the comment that publishes a ticket's areas and plan files.

        Args:
            ticket_id (str): The ticket.
            paths (Sequence[str]): The areas and plan files, with either path separator.

        Returns:
            str: The body of the comment, its paths normalised, unique and sorted.
        """
        written = sorted({path.replace("\\", "/").strip() for path in paths} - {""})
        lines = [self.MARKER.format(ticket=ticket_id), "", self.HEADING.format(ticket=ticket_id)]
        if written:
            lines.append("")
            lines.extend(self.PATH_LINE.format(path=path) for path in written)
        self.logger.debug("The record of %s holds %d paths.", ticket_id, len(written))
        return "\n".join(lines) + "\n"

    def paths(self, ticket_id: str, comments: Sequence[str]) -> Optional[List[str]]:
        """Read the areas and plan files of the last record of a ticket.

        Args:
            ticket_id (str): The ticket.
            comments (Sequence[str]): The comments of its item, oldest first.

        Returns:
            Optional[List[str]]: The sorted paths, or ``None`` when no comment is a record of the ticket.
        """
        marker = self.MARKER.format(ticket=ticket_id)
        for comment in reversed(comments):
            lines = comment.splitlines()
            if next((line.strip() for line in lines if line.strip()), "") == marker:
                found = sorted(path for path in map(self._path, lines) if path is not None)
                self.logger.debug("The last record of %s holds %d paths.", ticket_id, len(found))
                return found
        self.logger.debug("No comment is a record of %s.", ticket_id)
        return None
