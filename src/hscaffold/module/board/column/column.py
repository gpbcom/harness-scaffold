from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.pm.column.config import ProjectManagementColumnsConfig
from hscaffold.model.extension.adapter.pm.column.mapping.mapping import ColumnMapping
from hscaffold.model.extension.adapter.pm.enums import TicketState


class BoardColumn:
    """The column of each ticket state on the project tool.

    Attributes:
        logger (Logger): Logger instance.
    """

    def __init__(self, logger: Optional[Logger] = None) -> None:
        """Create the board columns.

        Args:
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def mapping(self, config: HarnessConfig) -> ColumnMapping:
        """Map each ticket state to its column, from ``project-management.columns``.

        Args:
            config (HarnessConfig): The harness configuration.

        Returns:
            ColumnMapping: The written names, or the default names when the section is absent.
        """
        columns = config.project_management.columns
        if columns is None:
            self.logger.debug("No columns are written, the default names are used.")
            columns = ProjectManagementColumnsConfig()
        mapping = ColumnMapping(
            backlog=columns.backlog,
            ready=columns.ready,
            planned=columns.planned,
            running=columns.running,
            in_review=columns.in_review,
            done=columns.done,
        )
        self.logger.debug("Mapped the ticket states to their columns: %s.", mapping)
        return mapping

    async def missing(self, adapter: ProjectToolAdapter, mapping: ColumnMapping, state: TicketState) -> Optional[str]:
        """Find the column of a state when the tool lacks it, so that no move is made.

        Args:
            adapter (ProjectToolAdapter): The project tool.
            mapping (ColumnMapping): The columns of the ticket states.
            state (TicketState): The state a card is to be moved to.

        Returns:
            Optional[str]: The column the tool lacks, or ``None`` when the tool has it.

        Raises:
            SEProjectToolError: If the adapter cannot check the columns of the tool.
        """
        if state in await adapter.check_columns(mapping):
            column = mapping.column_for(state)
            self.logger.debug("The tool lacks the column %s of the state %s.", column, state.value)
            return column
        self.logger.debug("The tool has the column of the state %s.", state.value)
        return None
