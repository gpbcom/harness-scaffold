from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.notify.sink.command.run.run import CommandSinkRun


class CommandSinkRunFactory(RunnableFactory[CommandSinkRun]):
    """Builds the runs of the program of a command sink.

    Attributes:
        arguments (List[str]): The program and its arguments.
        timeout_s (float): The most the program is waited for, in seconds.
        logger (Logger): Logger of the factory.
    """

    def __init__(self, arguments: List[str], timeout_s: float, logger: Optional[Logger] = None) -> None:
        """Create the factory.

        Args:
            arguments (List[str]): The program and its arguments.
            timeout_s (float): The most the program is waited for, in seconds.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.arguments = arguments
        self.timeout_s = timeout_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> CommandSinkRun:
        """Build a new run.

        Returns:
            CommandSinkRun: A run of the program, not yet initialised.
        """
        return CommandSinkRun(self.arguments, self.timeout_s)
