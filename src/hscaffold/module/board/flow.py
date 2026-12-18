from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.core.config.exception import SEHarnessFileError
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.core.config.harness.config.exception import SEInvalidHarnessConfigException
from hscaffold.module.board.exception import SEBoardConfigRefused, SEBoardModuleOff


class BoardFlow:
    """What every board command shares: the project root and its configuration.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the flow.

    Notes:
        - **The content of the configuration file is never logged**, only its path and the error type.
    """

    CONFIG_FILE: ClassVar[str] = "harness.yaml"

    def __init__(
        self,
        root: Path,
        console: Optional[TerminalConsole] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the flow.

        Args:
            root (Path): The project root.
            console (Optional[TerminalConsole]): The console to use, a new one when ``None``.
            logger (Optional[Logger]): The logger to use, a module logger when ``None``.
        """
        self.root = root
        self.console = console if console else TerminalConsole()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def harness(self) -> HarnessConfig:
        """Load ``harness.yaml`` of the project.

        Returns:
            HarnessConfig: The validated configuration.

        Raises:
            SEBoardConfigRefused: When the file is missing, unreadable, unparsable or invalid.
            SEBoardModuleOff: When ``modules.board`` is false.
        """
        path = self.root / self.CONFIG_FILE
        try:
            config = HarnessConfigFile().load(path)
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.error("The %s cannot be used: %s.", self.CONFIG_FILE, type(error).__name__)
            raise SEBoardConfigRefused(f"Cannot use {self.CONFIG_FILE}: {error.cause}", error.action) from error
        if not config.modules.board:
            self.logger.error("The board module is off.")
            raise SEBoardModuleOff(
                "The board module is off.",
                f"Set modules.board to true in {self.CONFIG_FILE}.",
            )
        self.logger.debug("Loaded %s.", path)
        return config
