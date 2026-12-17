from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from pathlib import Path
from typing import Dict, List, Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.rule.enforcer.command.run import EnforcerCommandRun


class EnforcerCommandRunFactory(RunnableFactory[EnforcerCommandRun]):
    """Factory that builds the run of a command enforcer's tool.

    Attributes:
        arguments (List[str]): The executable and its arguments.
        cwd (Path): The folder the tool runs in.
        environment (Dict[str, str]): The variables added to the environment of the tool.
        logger (Logger): Logger instance.
    """

    def __init__(
        self,
        arguments: List[str],
        cwd: Path,
        environment: Dict[str, str],
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            arguments (List[str]): The executable and its arguments.
            cwd (Path): The folder the tool runs in.
            environment (Dict[str, str]): The variables added to the current environment.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.arguments = list(arguments)
        self.cwd = cwd
        self.environment = dict(environment)
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> EnforcerCommandRun:
        """Build a new run.

        Returns:
            EnforcerCommandRun: A new run, not yet initialised.
        """
        self.logger.debug("Creating an enforcer command run for %s.", self.arguments[:1])
        return EnforcerCommandRun(self.arguments, self.cwd, self.environment)
