from __future__ import annotations

# Standard library imports
import re
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, List, Optional, Set

# First-party imports
from hscaffold.model.module.rule.efficiency.epic.epic import EpicFacts
from hscaffold.module.rule.efficiency.exception import (
    SEEfficiencyEpicInvalidError,
    SEEfficiencyEpicUnknownError,
)
from hscaffold.module.rule.efficiency.fact.fact import PhaseFactsReader
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap
from hscaffold.module.ticket.start.rule.done.done import DoneTickets


class EpicFactsReader(PhaseFactsReader):
    """Collects the facts of an epic from the repository, the same way at each read.

    Attributes:
        EPIC_PATTERN (ClassVar[str]): The pattern of an epic, ``E``, its phase number, a dot and its number.
        logger (Logger): The logger of the class.

    Notes:
        - **No ticket text is logged**, only counts and identifiers.
        - A figure that PROGRESS.md does not hold is ``None``, meaning not known.
        - The pull-request figures are never known, as no host is read.
    """

    EPIC_PATTERN: ClassVar[str] = r"^E\d+\.\d+$"

    def __init__(
        self,
        root: Path,
        roadmap: Optional[Roadmap] = None,
        done: Optional[DoneTickets] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the reader.

        Args:
            root (Path): The project root.
            roadmap (Optional[Roadmap]): The roadmap to use, a new one when ``None``.
            done (Optional[DoneTickets]): The definition of done to use, one on the configured branch when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__(root, roadmap, done)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _epic_of(self, text: Optional[str]) -> Optional[str]:
        """Take the epic id from the epic cell of a row.

        Args:
            text (Optional[str]): The cell, as ``E5.2 Tickets``, or ``None``.

        Returns:
            Optional[str]: The first word, or ``None`` when the row has no epic.
        """
        return text.split()[0] if text and text.split() else None

    def _key(self, text: str) -> int:
        """Give the number of an identifier part for sorting.

        Args:
            text (str): The part, as ``5``.

        Returns:
            int: The number.
        """
        return int(text)

    ############################
    # Publicly Exposed Methods #
    ############################

    def epic(self, text: str) -> str:
        """Check that a text is an epic.

        Args:
            text (str): The text, as ``E5.2``.

        Returns:
            str: The text, stripped.

        Raises:
            SEEfficiencyEpicInvalidError: If the text is not an epic id.
        """
        epic = text.strip()
        if not re.match(self.EPIC_PATTERN, epic):
            self.logger.error("The epic is not written as E, a phase number, a dot and a number.")
            raise SEEfficiencyEpicInvalidError(
                "The epic is not written as E, a phase number, a dot and a number.",
                "Write the epic as E5.2, for example.",
            )
        self.logger.debug("Checked the epic %s.", epic)
        return epic

    def epic_ids(self) -> List[str]:
        """List the epics the roadmap's tickets name.

        Returns:
            List[str]: The epic ids, each once, sorted by phase number then epic number.
        """
        found: Set[str] = set()
        for row in self.roadmap.rows():
            epic = self._epic_of(row.epic)
            if epic:
                found.add(epic)
        ordered = sorted(found, key=lambda item: tuple(self._key(part) for part in item[1:].split(".")))
        self.logger.debug("Found %d epics.", len(ordered))
        return ordered

    def epic_ticket_ids(self, epic: str) -> List[str]:
        """List the roadmap tickets of an epic.

        Args:
            epic (str): The epic, as ``E5.2``.

        Returns:
            List[str]: The ticket IDs, sorted by phase number then ticket number.

        Raises:
            SEEfficiencyEpicUnknownError: If the roadmap holds no ticket of the epic.
        """
        found = [row.id for row in self.roadmap.rows() if self._epic_of(row.epic) == epic]
        if not found:
            self.logger.error("The roadmap holds no ticket of %s.", epic)
            raise SEEfficiencyEpicUnknownError(
                f"The roadmap holds no ticket of {epic}.",
                "Check the epic against the epic tables of the phase pages of the roadmap.",
            )
        ordered = sorted(found, key=lambda item: tuple(self._key(part) for part in item[1:].split(".")))
        self.logger.info("Found %d tickets in %s.", len(ordered), epic)
        return ordered

    def previous(self, epic: str) -> Optional[str]:
        """Give the epic just before another.

        Args:
            epic (str): The epic, as ``E5.2``.

        Returns:
            Optional[str]: The epic before it, or ``None`` for the first epic or one not listed.
        """
        ids = self.epic_ids()
        if epic not in ids or ids.index(epic) == 0:
            self.logger.debug("No epic before %s.", epic)
            return None
        return ids[ids.index(epic) - 1]

    async def read_epic(self, epic: str) -> EpicFacts:
        """Read the facts of an epic.

        Args:
            epic (str): The epic, as ``E5.2``.

        Returns:
            EpicFacts: The facts of its tickets in ID order, with no host available.

        Raises:
            SEEfficiencyEpicInvalidError: If the text is not an epic.
            SEEfficiencyEpicUnknownError: If the roadmap holds no ticket of the epic.
            SERuleConfigRefusedError: If no definition of done was given and ``harness.yaml`` cannot be used.
        """
        checked = self.epic(epic)
        ids = self.epic_ticket_ids(checked)
        finished: Set[str] = await self._done().done()
        tickets = [self.ticket(item, item in finished) for item in ids]
        self.logger.info("Read the facts of %d tickets of %s.", len(tickets), checked)
        return EpicFacts.model_validate({"epic": checked, "tickets": tickets, "host-available": False})
