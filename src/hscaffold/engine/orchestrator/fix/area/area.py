from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional, Sequence


class TicketArea:
    """Tells whether a path lies in the areas of a ticket (REQ-T06-35).

    Attributes:
        areas (List[str]): The normalised areas, in the given order.
        logger (Logger): The logger of the class.

    Notes:
        - An area ending with ``/`` holds every path below it, any other area holds only the path equal to it.
        - Paths are compared case-sensitively.
        - The empty entries and ``*`` are left out, so that no entry opens the whole repository.
    """

    def __init__(self, areas: Sequence[str], logger: Optional[Logger] = None) -> None:
        """Create the areas of a ticket.

        Args:
            areas (Sequence[str]): The areas of the ticket, as written.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.logger = logger if logger else getLogger(__name__)
        normalised = (self._normalise(area) for area in areas)
        self.areas: List[str] = [area for area in normalised if area not in ("", "*")]

    ############################
    # Internal Helpers Methods #
    ############################

    def _normalise(self, path: str) -> str:
        """Write a path or an area with ``/`` separators and no leading ``./``.

        Args:
            path (str): The path or area as written.

        Returns:
            str: The normalised text, its trailing ``/`` kept.
        """
        cleaned = path.replace("\\", "/")
        while cleaned.startswith("./"):
            cleaned = cleaned[2:]
        self.logger.debug("Normalised %s to %s.", path, cleaned)
        return cleaned

    ############################
    # Publicly Exposed Methods #
    ############################

    def holds(self, path: str) -> bool:
        """Tell whether one of the areas holds a path.

        Args:
            path (str): The relative path.

        Returns:
            bool: True when an area is the path, or is a folder above it written with a trailing ``/``.
        """
        target = self._normalise(path)
        held = any(target == area or (area.endswith("/") and target.startswith(area)) for area in self.areas)
        self.logger.debug("Path %s is in the ticket's areas: %s.", path, held)
        return held
