from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Tuple


class TicketText:
    """The small readings of a roadmap's text: ticket IDs, table cells and titles.

    Attributes:
        TICKET_ID (re.Pattern[str]): A ticket ID, ``T<phase>.<number>``.
        logger (Logger): Logger instance.
    """

    TICKET_ID: ClassVar[re.Pattern[str]] = re.compile(r"T(\d+)\.(\d+)")

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def key(self, ticket: str) -> Tuple[int, int]:
        """Sort ticket IDs by phase, then number.

        Args:
            ticket (str): A ticket ID.

        Returns:
            Tuple[int, int]: The phase and the number, or ``(99, 99)`` for another name.
        """
        self.logger.debug("Sorting ticket IDs by phase, then number.")
        match = self.TICKET_ID.match(ticket)
        return (int(match.group(1)), int(match.group(2))) if match else (99, 99)

    def cells(self, line: str) -> List[str]:
        """Split a table row into its cells, without the anchors.

        Args:
            line (str): A row of a Markdown table.

        Returns:
            List[str]: The text of each cell.
        """
        return [re.sub(r'<a id="[^"]+"></a>', "", cell).strip() for cell in line.strip().strip("|").split("|")]

    def expand(self, text: str) -> List[str]:
        """Return the ticket IDs of a text, ``T0.01 to T0.03`` included.

        Args:
            text (str): A text that names tickets.

        Returns:
            List[str]: The IDs of the ranges first, then the ones written alone.
        """
        self.logger.debug("Returning the ticket IDs of a text, ``T0.01 to T0.03`` included.")
        found = [
            f"T{a}.{n:02d}"
            for a, b, c in re.findall(r"T(\d+)\.(\d+) to T\d+\.(\d+)", text)
            for n in range(int(b), int(c) + 1)
        ]
        return found + re.findall(r"T\d+\.\d+", text)

    def short(self, text: str) -> str:
        """Shorten a ticket row to a title.

        Args:
            text (str): The text of the row.

        Returns:
            str: Its first clause, at most 112 characters.
        """
        self.logger.debug("Shortening a ticket row to a title.")
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text).replace("`", "").replace("**", "")
        text = re.split(r"(?<=[a-z)]): |; | \((?!UC-|BR-|S-F|E-F|FL-|REQ-|D\d|F\d|T\d)|\. ", text)[0]
        return text[:110].rsplit(" ", 1)[0] + "…" if len(text) > 112 else text
