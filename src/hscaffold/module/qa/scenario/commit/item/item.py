from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# First-party imports
from hscaffold.model.module.qa.model import QaModel
from hscaffold.module.qa.scenario.exception import SEScenarioTicketUnreadable


class TicketItems:
    """The specification items a ticket delivers, read from its ``TICKET.md``.

    Attributes:
        ID_PATTERN (ClassVar[str]): The pattern of a specification ID.
        ID_SEPARATOR (ClassVar[str]): The character every ID of an item holds.
        LINK_PATTERN (ClassVar[str]): The pattern of a Markdown link, whose group is its label.
        STRIPPED_CHARACTERS (ClassVar[str]): The characters stripped from each word of a label.
        logger (Logger): The logger of the reader.
    """

    ID_PATTERN: ClassVar[str] = QaModel.SPEC_ID_PATTERN
    ID_SEPARATOR: ClassVar[str] = "-"
    LINK_PATTERN: ClassVar[str] = r"\[([^\[\]]*)\]\([^)]*\)"
    STRIPPED_CHARACTERS: ClassVar[str] = "`*_:,;()"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader.

        Args:
            logger (Optional[Logger]): The logger to use, a module logger by default.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def read(self, ticket: Path) -> List[str]:
        """Read the specification IDs that the links of a ticket name.

        Args:
            ticket (Path): The ``TICKET.md`` file.

        Returns:
            List[str]: The IDs of the link labels, unique and sorted.

        Raises:
            SEScenarioTicketUnreadable: If the file is missing or cannot be read.

        Notes:
            - A ticket, phase, sprint or decision ID holds no ``-``, so it is not kept.
        """
        try:
            text = ticket.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            self.logger.error("The ticket %s cannot be read: %s.", ticket, type(error).__name__)
            raise SEScenarioTicketUnreadable(
                f"Cannot read the ticket {ticket} ({type(error).__name__}).",
                "Check that the ticket's TICKET.md exists and is UTF-8 text, then run the command again.",
            ) from error
        found: Set[str] = set()
        for label in re.findall(self.LINK_PATTERN, text):
            for word in label.split():
                token = word.strip(self.STRIPPED_CHARACTERS)
                if self.ID_SEPARATOR in token and re.fullmatch(self.ID_PATTERN, token):
                    found.add(token)
        self.logger.info("Read %d specification items of the ticket %s.", len(found), ticket)
        return sorted(found)
