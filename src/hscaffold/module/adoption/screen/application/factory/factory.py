from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.adoption.screen.application.application import RunningApplication


class RunningApplicationFactory(RunnableFactory[RunningApplication]):
    """Build the running applications of one project.

    Attributes:
        command (str): The start command.
        base_url (str): The address that answers once the application is up.
        folder (Path): The working folder of the command.
        start_timeout_s (int): The time the address has to answer.
        logger (Logger): Logger instance.
    """

    def __init__(
        self, command: str, base_url: str, folder: Path, start_timeout_s: int, logger: Optional[Logger] = None
    ) -> None:
        """Create the factory.

        Args:
            command (str): The start command.
            base_url (str): The address that answers once the application is up.
            folder (Path): The working folder of the command.
            start_timeout_s (int): The time the address has to answer.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.command = command
        self.base_url = base_url
        self.folder = folder
        self.start_timeout_s = start_timeout_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> RunningApplication:
        """Build a new application with these settings.

        Returns:
            RunningApplication: The application, not started.
        """
        self.logger.debug("Creating the running application of %s.", self.folder)
        return RunningApplication(self.command, self.base_url, self.folder, self.start_timeout_s)
