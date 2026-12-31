from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.mcp.catalog.catalog import McpCatalog
from hscaffold.module.mcp.catalog.catalog import McpCatalogSection
from hscaffold.module.mcp.dispatch.dispatch import McpDispatch
from hscaffold.module.mcp.library.library import McpLibrary
from hscaffold.module.mcp.server.server import McpServer
from hscaffold.module.mcp.tool.board.board import BoardShowTool
from hscaffold.module.mcp.tool.doctor.doctor import DoctorTool
from hscaffold.module.mcp.tool.progress.progress import ProgressReportTool
from hscaffold.module.mcp.tool.ticket.ticket import TicketStatusTool
from hscaffold.module.mcp.tool.tool import McpTool
from hscaffold.module.mcp.tool.watch.watch import PullRequestWatchTool


class McpServerFactory(RunnableFactory[McpServer]):
    """Factory that builds the read-only MCP server of a project.

    Attributes:
        roots (ScopeRoots): The root folder of each scope.
        engine_version (str): The version of the running engine.
        lookup (Optional[AdapterLookup]): The adapters the doctor reads.
        catalog(Optional[McpCatalog]): The catalogue of the tools.
        library (Optional[McpLibrary]): The loader of the MCP library.
        logger (Logger): The logger of the class.
    """

    def __init__(
        self,
        roots: ScopeRoots,
        engine_version: str,
        lookup: Optional[AdapterLookup] = None,
        catalog: Optional[McpCatalog] = None,
        library: Optional[McpLibrary] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            roots (ScopeRoots): The root folder of each scope.
            engine_version (str): The version of the running engine.
            lookup (Optional[AdapterLookup]): The adapters, the doctor's own when ``None``.
            catalog(Optional[McpCatalog]): The catalogue, the shipped one when ``None``.
            library (Optional[McpLibrary]): The loader of the MCP library, the server's own when ``None``.
            logger (Optional[Logger]): Logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.roots = roots
        self.engine_version = engine_version
        self.lookup = lookup
        self.catalog = catalog
        self.library = library
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> McpServer:
        """Build a new server with its five tools.

        Returns:
            McpServer: A new server, not yet initialised.

        Raises:
            SEMcpCatalogUnreadable: If no catalogue was given and the shipped one cannot be read.
        """
        catalog = self.catalog if self.catalog else McpCatalogSection().read()
        tools: List[McpTool] = [
            BoardShowTool(self.roots.project),
            TicketStatusTool(self.roots.project),
            ProgressReportTool(self.roots.project),
            PullRequestWatchTool(self.roots.project),
            DoctorTool(self.roots, self.engine_version, self.lookup),
        ]
        self.logger.debug("Creating the MCP server with %d tools.", len(tools))
        return McpServer(McpDispatch(catalog, tools), self.engine_version, self.library)
