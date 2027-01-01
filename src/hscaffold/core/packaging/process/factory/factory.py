from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.core.packaging.process.process import PackagingProcess
from hscaffold.core.runnable.factory.factory import RunnableFactory


class PackagingProcessFactory(RunnableFactory[PackagingProcess]):
    """Factory that builds one process of a packaging step.

    Attributes:
        arguments (List[str]): The program and its arguments.
        logger (Logger): Logger instance.
    """

    def __init__(self, arguments: List[str], logger: Optional[Logger] = None) -> None:
        """Create the factory.

        Args:
            arguments (List[str]): The program and its arguments.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.arguments = arguments
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> PackagingProcess:
        """Build a new packaging process.

        Returns:
            PackagingProcess: A new process, not yet run.
        """
        self.logger.debug("Creating a process of %s.", self.arguments[0])
        return PackagingProcess(self.arguments)
