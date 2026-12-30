from __future__ import annotations

# Standard library imports
import re
from difflib import get_close_matches
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.module.board.record.record import BoardRecord
from hscaffold.model.module.board.release.definition.definition import ReleaseDefinition
from hscaffold.model.module.board.release.definition.enums import ReleaseStepKind


class ReleaseSteps:
    """The roadmap IDs and the tickets of the step of a release (BR-F6-10).

    Attributes:
        LINK_PATTERN (ClassVar[str]): The pattern of a Markdown link, its first group the text.
        SEPARATOR (ClassVar[str]): The separator of the IDs of a cell.
        CLOSEST_MAX (ClassVar[int]): The most IDs offered for an unknown one.
        CLOSEST_CUTOFF_MIN (ClassVar[float]): The smallest similarity of an ID offered, from 0 to 1.
        records (Sequence[BoardRecord]): The board records of the roadmap.
        logger (Logger): The logger of the steps.
    """

    LINK_PATTERN: ClassVar[str] = r"\[([^\]]*)\]\([^)]*\)"
    SEPARATOR: ClassVar[str] = ","
    CLOSEST_MAX: ClassVar[int] = 3
    CLOSEST_CUTOFF_MIN: ClassVar[float] = 0.6

    def __init__(self, records: Sequence[BoardRecord], logger: Optional[Logger] = None) -> None:
        """Create the steps of a roadmap.

        Args:
            records (Sequence[BoardRecord]): The board records of the roadmap.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        self.records = records
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _number(self, ticket_id: str) -> Tuple[int, ...]:
        """Give the numbers of a ticket ID, to order tickets by.

        Args:
            ticket_id (str): A ticket ID, such as ``T1.02``.

        Returns:
            Tuple[int, ...]: The phase number and the ticket number.
        """
        return tuple(int(part) for part in ticket_id[1:].split("."))

    ############################
    # Publicly Exposed Methods #
    ############################

    def known(self) -> List[str]:
        """List every roadmap ID of the records.

        Returns:
            List[str]: The IDs, in record order.
        """
        return [record.roadmap_id for record in self.records]

    def parse(self, text: str) -> List[str]:
        """Split a ``Reached when`` cell into its parts.

        Args:
            text (str): The cell, its IDs separated by commas, each possibly a Markdown link.

        Returns:
            List[str]: The stripped parts in the order written, a link read as its text and empty parts dropped.
        """
        plain = re.sub(self.LINK_PATTERN, r"\1", text)
        parts = [part.strip() for part in plain.split(self.SEPARATOR) if part.strip()]
        self.logger.debug("The cell holds %d parts.", len(parts))
        return parts

    def kind(self, ids: Sequence[str]) -> Optional[ReleaseStepKind]:
        """Tell the kind of a step.

        Args:
            ids (Sequence[str]): The parts of the step.

        Returns:
            Optional[ReleaseStepKind]: The kind for one phase, one epic or distinct tickets, ``None`` for anything else.
        """
        shaped = all(re.fullmatch(ReleaseDefinition.ID_PATTERN, part) for part in ids)
        if not ids or not shaped or len(set(ids)) != len(ids) or len({part[0] for part in ids}) != 1:
            self.logger.debug("The parts %s form no step.", ids)
            return None
        found = next(kind for kind, prefix in ReleaseDefinition.STEP_PREFIXES.items() if prefix == ids[0][0])
        if found != ReleaseStepKind.TICKETS and len(ids) > 1:
            self.logger.debug("The parts %s name several phases or epics.", ids)
            return None
        self.logger.debug("The parts %s form a step of kind %s.", ids, found.value)
        return found

    def unknown(self, ids: Sequence[str]) -> List[str]:
        """Find the IDs the roadmap does not have.

        Args:
            ids (Sequence[str]): The IDs to look for.

        Returns:
            List[str]: The unknown IDs, in the order given.
        """
        known = set(self.known())
        missing = [roadmap_id for roadmap_id in ids if roadmap_id not in known]
        self.logger.debug("%d IDs are not in the roadmap.", len(missing))
        return missing

    def closest(self, roadmap_id: str) -> List[str]:
        """Find the IDs of the roadmap closest to an unknown one.

        Args:
            roadmap_id (str): The unknown ID.

        Returns:
            List[str]: At most ``CLOSEST_MAX`` IDs, the closest first.
        """
        return get_close_matches(roadmap_id, self.known(), n=self.CLOSEST_MAX, cutoff=self.CLOSEST_CUTOFF_MIN)

    def tickets(self, kind: ReleaseStepKind, ids: Sequence[str]) -> List[str]:
        """List the tickets of a step.

        Args:
            kind (ReleaseStepKind): The kind of the step.
            ids (Sequence[str]): The IDs of the step.

        Returns:
            List[str]: The ticket IDs, ordered by phase number then ticket number.
        """
        match kind:
            case ReleaseStepKind.TICKETS:
                found = list(ids)
            case ReleaseStepKind.EPIC:
                found = [record.roadmap_id for record in self.records if record.parent in ids]
            case ReleaseStepKind.PHASE:
                epics = {record.roadmap_id for record in self.records if record.parent in ids}
                found = [record.roadmap_id for record in self.records if record.parent in epics]
        self.logger.debug("The step holds %d tickets.", len(found))
        return sorted(found, key=self._number)
