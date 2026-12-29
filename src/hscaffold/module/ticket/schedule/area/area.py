from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from typing import ClassVar, List, Optional

# First-party imports
from hscaffold.model.module.ticket.schedule.kind.kind import AreaKind


class TicketAreas:
    """The areas a ticket changes, read as paths of the repository (REQ-T04-12).

    Attributes:
        ANY (ClassVar[str]): The area that stands for every area.
        logger (Logger): Logger instance.
    """

    ANY: ClassVar[str] = "*"

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the reader of areas.

        Args:
            logger (Optional[Logger]): Logger instance.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _holds(self, first: str, second: str) -> bool:
        """Tell whether two paths are equal or one lies below the other by whole segments.

        Args:
            first (str): One path.
            second (str): The other path.

        Returns:
            bool: ``True`` when changing one may change the other.
        """
        return first == second or first.startswith(f"{second}/") or second.startswith(f"{first}/")

    ############################
    # Publicly Exposed Methods #
    ############################

    def areas(self, text: str) -> List[str]:
        """Return the areas a text names, as paths separated by commas.

        Args:
            text (str): The areas as the ticket graph writes them.

        Returns:
            List[str]: The distinct paths, sorted, or ``["*"]`` when the text names none.
        """
        items = (item.strip().strip("`").strip().removeprefix("./").rstrip("/") for item in text.split(","))
        found = sorted({item for item in items if item})
        self.logger.debug("Read %d areas from %r.", len(found), text)
        return found if found else [self.ANY]

    def overlap(self, first: List[str], second: List[str]) -> bool:
        """Tell whether two lists of areas share a path.

        Args:
            first (List[str]): The areas of one ticket.
            second (List[str]): The areas of the other.

        Returns:
            bool: ``True`` when either holds every area, or a path of one holds or lies below a path of the other.
        """
        if self.ANY in first or self.ANY in second:
            self.logger.debug("One of the tickets holds every area.")
            return True
        return any(self._holds(mine, other) for mine in first for other in second)

    def kind(self, area: str, kinds: List[AreaKind]) -> Optional[AreaKind]:
        """Return the kind of an area.

        Args:
            area (str): One area.
            kinds (List[AreaKind]): The kinds, the first that matches winning.

        Returns:
            Optional[AreaKind]: The first kind whose pattern matches the start of the area, or ``None`` for every area
            or no match.
        """
        if area == self.ANY:
            self.logger.debug("Every area has no kind.")
            return None
        found = next((kind for kind in kinds if re.match(kind.pattern, area)), None)
        self.logger.debug("Area %r has the kind %s.", area, found.kind if found else None)
        return found
