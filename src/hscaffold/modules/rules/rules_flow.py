from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import ClassVar, Optional

# First-party imports
from hscaffold.config.exceptions import SEHarnessFileError
from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.models.config.harness_config.exceptions import SEInvalidHarnessConfigException
from hscaffold.models.config.harness_config.harness_config import HarnessConfig
from hscaffold.models.config.rules.rules_config import RulesConfig
from hscaffold.modules.rules.exceptions import SERuleConfigRefusedError, SERuleModuleOffError
from hscaffold.terminal.consoles.console import TerminalConsole


class RulesFlow:
    """What every rules command shares: the project root, its configuration and its paths.

    Attributes:
        CONFIG_FILE (ClassVar[str]): The configuration file, in the project root.
        root (Path): The project root.
        console (TerminalConsole): The console everything is printed through.
        logger (Logger): The logger of the flow.

    Notes:
        - **No rule text is logged**, only paths, IDs and counts.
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
            SERuleConfigRefusedError: When the file is missing, unreadable, unparsable or invalid.
        """
        path = self.root / self.CONFIG_FILE
        try:
            config = HarnessConfigFile().load(path)
        except (SEHarnessFileError, SEInvalidHarnessConfigException) as error:
            self.logger.error("The %s cannot be used: %s.", self.CONFIG_FILE, type(error).__name__)
            raise SERuleConfigRefusedError(f"Cannot use {self.CONFIG_FILE}: {error.cause}", error.action) from error
        self.logger.debug("Loaded %s.", path)
        return config

    def settings(self, config: HarnessConfig) -> RulesConfig:
        """Give the settings of the rules module.

        Args:
            config (HarnessConfig): The configuration of the project.

        Returns:
            RulesConfig: The ``rules`` section, or its defaults when there is none.

        Raises:
            SERuleModuleOffError: When ``modules.rules`` is false.
        """
        if not config.modules.rules:
            self.logger.error("The rules module is off.")
            raise SERuleModuleOffError(
                "The rules module is off.",
                f"Set modules.rules to true in {self.CONFIG_FILE}.",
            )
        return config.rules if config.rules is not None else RulesConfig()

    def project_path(self, relative: str) -> Path:
        """Join the project root and a POSIX relative path.

        Args:
            relative (str): The path below the root, written with ``/``.

        Returns:
            Path: The path on this system.
        """
        return self.root.joinpath(*relative.split("/"))
