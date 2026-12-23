from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Dict, Optional

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.module.ticket.opening.roadmap.roadmap import Roadmap


class WorkflowPackProposal:
    """The workflow pack that the size of a ticket proposes (UC-F5-12).

    Attributes:
        SECTION (ClassVar[str]): The section of ``app.yaml`` that maps a size to a pack name.
        roadmap (Roadmap): The reader of the sizes.
        logger (Logger): The logger of the proposal.

    Notes:
        - The proposal costs no AI call: it reads the ticket graph and ``app.yaml`` only.
    """

    SECTION: ClassVar[str] = "workflow-proposal"

    def __init__(self, root: Path, roadmap: Optional[Roadmap] = None, logger: Optional[Logger] = None) -> None:
        """Create the proposal.

        Args:
            root (Path): The project root.
            roadmap (Optional[Roadmap]): The reader of the sizes, one of ``root`` when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.roadmap = roadmap if roadmap else Roadmap(root)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _mapping(self) -> Dict[str, str]:
        """Read the mapping of sizes to pack names.

        Returns:
            Dict[str, str]: The pack name of each size, empty when the section is not a mapping of strings.

        Raises:
            SEAppConfigUnreadable: If ``app.yaml`` cannot be read.
        """
        section = AppConfigFile().find(self.SECTION)
        if isinstance(section, dict) and all(
            isinstance(size, str) and isinstance(pack, str) for size, pack in section.items()
        ):
            self.logger.debug("Read the packs of %d sizes.", len(section))
            return {str(size): str(pack) for size, pack in section.items()}
        self.logger.warning(
            "The section %s is not a mapping of sizes to pack names, so no pack is proposed.", self.SECTION
        )
        return {}

    ############################
    # Publicly Exposed Methods #
    ############################

    def propose(self, ticket_id: str) -> Optional[str]:
        """Propose the pack of a ticket from its size.

        Args:
            ticket_id (str): The ticket ID, as ``T5.06``.

        Returns:
            Optional[str]: The pack name, or ``None`` when the ticket has no size or its size maps to no pack.

        Raises:
            SETicketRoadmapUnreadable: If the ticket graph is missing or not JSON.
            SEAppConfigUnreadable: If ``app.yaml`` cannot be read.
        """
        size = self.roadmap.size(ticket_id)
        pack = self._mapping().get(size) if size else None
        self.logger.debug("The size of %s proposes %s.", ticket_id, pack)
        return pack
