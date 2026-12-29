from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Callable, ClassVar, Optional

# Third-party imports
import typer

# First-party imports
from hscaffold.command.lifecycle.lifecycle import LifecycleCommand
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.version.version import PackageVersion
from hscaffold.module.mcp.library.library import McpLibrary
from hscaffold.module.mcp.server.factory.factory import McpServerFactory


class McpCommand(LifecycleCommand):
    """Command class of ``hscaffold mcp``, which holds no logic and calls the MCP server module.

    Attributes:
        NAME (str): Name of the command group.
        HELP (str): Help of the group.
        SERVE_HELP (str): Help of ``mcp serve``.
        version (PackageVersion): Reader of the installed version, which the server announces.
        library (Optional[McpLibrary]): Loader of the MCP library, ``None`` for the server's own.
        logger (Logger): Logger instance.
    """

    NAME: ClassVar[str] = "mcp"
    HELP: ClassVar[str] = "Serve the read-only MCP server of the engine to an AI coding tool."
    SERVE_HELP: ClassVar[str] = "Serve the read-only tools over standard input and output until the input closes."

    def __init__(
        self,
        version: Optional[PackageVersion] = None,
        library: Optional[McpLibrary] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the command.

        Args:
            version (Optional[PackageVersion]): Reader of the version, a default one when ``None``.
            library (Optional[McpLibrary]): Loader of the MCP library, the server's own when ``None``.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.version = version or PackageVersion()
        self.library = library
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def callback(self) -> Callable[..., None]:
        """Give the method Typer runs for ``hscaffold mcp``.

        Returns:
            Callable[..., None]: The bound ``serve`` method.
        """
        return self.serve

    def register(self, app: typer.Typer) -> None:
        """Add the ``mcp`` group, with its ``serve`` sub-command, to a Typer application.

        Args:
            app (typer.Typer): The application.
        """
        group = typer.Typer(name=self.NAME, help=self.HELP, no_args_is_help=True)
        group.command(name="serve", help=self.SERVE_HELP)(self.serve)
        app.add_typer(group, name=self.NAME, help=self.HELP)
        self.logger.debug("Registered the %s group.", self.NAME)

    def serve(self, ctx: typer.Context) -> None:
        """Serve the read-only tools over standard input and output until the input closes.

        Args:
            ctx (typer.Context): Context of the invocation.

        Raises:
            SEMcpLibraryMissing: If the MCP library is not installed.
            SEMcpCatalogUnreadable: If the shipped catalogue cannot be read.
        """
        self.logger.debug("Mcp serve.")
        server = McpServerFactory(self._roots(), self.version.read(), library=self.library).create()
        asyncio.run(server.execute())
        self._leave(ctx, ExitCode.SUCCESS)
