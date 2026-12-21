from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Sequence, Tuple

# First-party imports
from hscaffold.model.module.qa.persona.persona import QaPersona


class PersonaTable:
    """The plain table of personas and their specification counts.

    Attributes:
        HEADERS (ClassVar[Tuple[str, str, str, str, str]]): The titles of the columns.
        SEPARATOR (ClassVar[str]): The text between two cells of a line.
        logger (Logger): The logger of the table.
    """

    HEADERS: ClassVar[Tuple[str, str, str, str, str]] = ("id", "spec-name", "kind", "status", "specs")
    SEPARATOR: ClassVar[str] = "  "

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the table.

        Args:
            logger (Optional[Logger]): The logger to use, or ``None`` for the module's own.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _row(self, persona: QaPersona) -> List[str]:
        """Return the cells of one persona.

        Args:
            persona (QaPersona): The persona.

        Returns:
            List[str]: Its id, specification name, kind, status and specification count.
        """
        return [persona.id, persona.spec_name, persona.kind.value, persona.status.value, str(len(persona.spec_refs))]

    ############################
    # Publicly Exposed Methods #
    ############################

    def lines(self, personas: Sequence[QaPersona]) -> List[str]:
        """Render the header line then one line per persona.

        Args:
            personas (Sequence[QaPersona]): The personas, in the order to print.

        Returns:
            List[str]: The lines of the table, with no colour and no trailing space.

        Notes:
            - Each cell is left-aligned and padded to the widest cell of its column.
        """
        rows = [list(self.HEADERS)] + [self._row(persona) for persona in personas]
        widths = [max(len(row[index]) for row in rows) for index in range(len(self.HEADERS))]
        self.logger.debug("Rendering %d persona rows.", len(personas))
        return [
            self.SEPARATOR.join(cell.ljust(widths[index]) for index, cell in enumerate(row)).rstrip() for row in rows
        ]
