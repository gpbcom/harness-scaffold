from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.core.config.app.file import AppConfigFile
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.model.engine.orchestrator.run.agent.kind.catalog.catalog import AgentKindCatalog
from hscaffold.model.engine.orchestrator.run.agent.kind.enums import AgentToolSet
from hscaffold.model.engine.orchestrator.run.agent.kind.table.table import AgentKindTable


class TicketRequestBuilder(AgentRunRequestBuilder):
    """The request builder of the ticket module's calls, which keeps every kind they ask read-only.

    Attributes:
        config (AppConfigFile): The configuration file the catalogue is read from.
        logger (Logger): The logger of the class.
        cache (Optional[AgentKindCatalog]): The read-only catalogue, once built.

    Notes:
        - No agent of the ticket module may change a file (D47), so an editing kind is given the read-only tools.
        - The catalogue of app.yaml is left unchanged.
    """

    def __init__(self, config: Optional[AppConfigFile] = None, logger: Optional[Logger] = None) -> None:
        """Create the builder.

        Args:
            config (Optional[AppConfigFile]): The configuration file, the one shipped with the engine by default.
            logger (Optional[Logger]): The logger to use, a module one by default.
        """
        super().__init__(config)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def kind_catalog(self) -> AgentKindCatalog:
        """Give the shipped catalogue with every editing kind made read-only, building it on the first call only.

        Returns:
            AgentKindCatalog: The catalogue, with the tier and timeout of each kind kept.

        Raises:
            SEAgentKindCatalogUnreadable: If the section cannot be read or is not valid.
        """
        if self.cache is not None:
            self.logger.debug("The read-only catalogue of the agent kinds is already built.")
            return self.cache
        shipped = super().kind_catalog()
        entries = {kind: shipped.kinds.entry(kind) for kind in shipped.kinds.listed()}
        kinds = AgentKindTable.model_validate(
            {
                kind: entry.model_copy(update={"tools": AgentToolSet.READ_ONLY})
                if entry.tools == AgentToolSet.EDITING
                else entry
                for kind, entry in entries.items()
            }
        )
        self.cache = shipped.model_copy(update={"kinds": kinds})
        self.logger.debug("Made the editing agent kinds read-only.")
        return self.cache
