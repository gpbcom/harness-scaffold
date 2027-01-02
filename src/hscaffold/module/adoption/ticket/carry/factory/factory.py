"""The factory of the carry-over runnable, which looks the adapters up from ``harness.yaml``."""

from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception import SEError
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.git.host import GitHostAdapter
from hscaffold.extension.adapter.lookup.lookup import AdapterLookup
from hscaffold.extension.adapter.pm.tool import ProjectToolAdapter
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.adoption.step.option.option import AdoptOptions
from hscaffold.module.adoption.ticket.carry.carry import TicketCarry


class TicketCarryFactory(RunnableFactory[TicketCarry]):
    """Builds the carry-over of the open tickets of one project.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration of the project.
        root (Path): The project.
        options (AdoptOptions): The values of ``--yes`` and ``--dry-run``.
        console (Optional[TerminalConsole]): The console, a new one when ``None``.
        board (Optional[ProjectToolAdapter]): The project tool, looked up when ``None``.
        host (Optional[GitHostAdapter]): The Git host, looked up when ``None``.
        logger (Logger): The logger of the factory.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(
        self,
        root: Path,
        options: AdoptOptions,
        console: Optional[TerminalConsole] = None,
        board: Optional[ProjectToolAdapter] = None,
        host: Optional[GitHostAdapter] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            root (Path): The project.
            options (AdoptOptions): The values of ``--yes`` and ``--dry-run``.
            console (Optional[TerminalConsole]): The console, a new one when ``None``.
            board (Optional[ProjectToolAdapter]): The project tool, looked up when ``None``.
            host (Optional[GitHostAdapter]): The Git host, looked up when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        super().__init__()
        self.root = root
        self.options = options
        self.console = console
        self.board = board
        self.host = host
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _config(self) -> Optional[HarnessConfig]:
        """Read the configuration of the project.

        Returns:
            Optional[HarnessConfig]: The configuration, ``None`` when the project has no ``harness.yaml``.

        Raises:
            SEError: If the file exists and is not a valid configuration.
        """
        path = self.root / self.CONFIG_FILE
        if not path.is_file():
            self.logger.debug("The project has no %s.", self.CONFIG_FILE)
            return None
        self.logger.debug("Reading %s.", path)
        return HarnessConfigFile().load(path)

    def _board(self, config: Optional[HarnessConfig]) -> Optional[ProjectToolAdapter]:
        """Give the project tool.

        Args:
            config (Optional[HarnessConfig]): The configuration, if any.

        Returns:
            Optional[ProjectToolAdapter]: The tool given, else the configured one, ``None`` when there is none.
        """
        if self.board or config is None:
            return self.board
        try:
            return AdapterLookup().project_tool(config)
        except SEError as error:
            self.logger.warning("No project tool, so no card is checked: %s.", type(error).__name__)
            return None

    def _host(self, config: Optional[HarnessConfig]) -> Optional[GitHostAdapter]:
        """Give the Git host.

        Args:
            config (Optional[HarnessConfig]): The configuration, if any.

        Returns:
            Optional[GitHostAdapter]: The host given, else the configured one, ``None`` when there is none.
        """
        if self.host or config is None:
            return self.host
        try:
            return AdapterLookup().git_host(config)
        except SEError as error:
            self.logger.warning("No Git host, so no pull request is checked: %s.", type(error).__name__)
            return None

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> TicketCarry:
        """Build a new carry-over.

        Returns:
            TicketCarry: The runnable, not yet initialised.

        Raises:
            SEError: If ``harness.yaml`` exists and is not valid.
        """
        config = None if self.board and self.host else self._config()
        self.logger.debug("Creating the carry-over of %s.", self.root)
        return TicketCarry(
            self.root,
            self.options,
            console=self.console,
            board=self._board(config),
            host=self._host(config),
        )
