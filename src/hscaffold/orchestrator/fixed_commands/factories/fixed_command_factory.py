from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Optional

# First-party imports
from hscaffold.orchestrator.fixed_commands.fixed_command import FixedCommand
from hscaffold.runnables.factories.runnable_factory import RunnableFactory


class FixedCommandFactory(RunnableFactory[FixedCommand]):
    """Factory that builds a fixed command.

    Attributes:
        arguments (List[str]): The executable and its arguments.
        cwd (Path): The folder the command runs in.
        logger (Logger): Logger instance.
    """

    def __init__(self, argv: List[str], cwd: Path, logger: Optional[Logger] = None) -> None:
        """Create the factory.

        Args:
            argv (List[str]): The executable and its arguments.
            cwd (Path): The folder the command runs in.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.arguments = list(argv)
        self.cwd = cwd
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> FixedCommand:
        """Build a new fixed command.

        Returns:
            FixedCommand: A new command, not yet initialised.
        """
        self.logger.debug("Creating a fixed command for %s.", self.arguments[:1])
        return FixedCommand(self.arguments, self.cwd)
