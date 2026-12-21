from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, Optional, Sequence


class RuleNumbering:
    """The counter that gives each extracted rule its id, never twice.

    Attributes:
        PREFIX (ClassVar[str]): The start of every rule id.
        PATTERN (ClassVar[str]): The pattern of an id, with its number captured.
        highest (int): The highest number taken or given so far.
        logger (Logger): The logger of the counter.
    """

    PREFIX: ClassVar[str] = "AR-"
    PATTERN: ClassVar[str] = r"AR-(\d+)"

    def __init__(self, taken: Sequence[str], logger: Optional[Logger] = None) -> None:
        """Create the counter.

        Args:
            taken (Sequence[str]): The ids already used, those that match no id are ignored.
            logger (Optional[Logger]): The logger of the counter.
        """
        self.logger = logger if logger else getLogger(__name__)
        self.highest = 0
        for identifier in taken:
            found = re.fullmatch(self.PATTERN, identifier)
            if found:
                self.highest = max(self.highest, int(found.group(1)))

    ############################
    # Publicly Exposed Methods #
    ############################

    def take(self) -> str:
        """Give the next id.

        Returns:
            str: ``AR-`` and the number one above the highest taken, on two digits at least.
        """
        self.highest += 1
        identifier = f"{self.PREFIX}{self.highest:02d}"
        self.logger.debug("Gave the rule id %s.", identifier)
        return identifier
