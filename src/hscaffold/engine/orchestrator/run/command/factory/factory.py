from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import List, Mapping, Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.engine.orchestrator.run.command.command import FixedCommand


class FixedCommandFactory(RunnableFactory[FixedCommand]):
    """Factory that builds a fixed command.

    Attributes:
        arguments (List[str]): The executable and its arguments.
        cwd (Path): The folder the command runs in.
        environment (Optional[Dict[str, str]]): Variables added to the engine's environment, ``None`` for none.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        argv: List[str],
        cwd: Path,
        environment: Optional[Mapping[str, str]] = None,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            argv (List[str]): The executable and its arguments.
            cwd (Path): The folder the command runs in.
            environment (Optional[Mapping[str, str]]): Variables set on top of the engine's environment for the
                process. The process inherits the engine's environment unchanged when omitted.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.arguments = list(argv)
        self.cwd = cwd
        self.environment = None if environment is None else dict(environment)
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
        return FixedCommand(self.arguments, self.cwd, environment=self.environment)
