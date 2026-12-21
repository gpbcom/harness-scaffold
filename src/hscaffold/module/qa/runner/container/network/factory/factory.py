from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional, Sequence

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.qa.runner.container.network.network import RunnerNetwork


class RunnerNetworkFactory(RunnableFactory[RunnerNetwork]):
    """Build the internal network of one run.

    Attributes:
        runtime (Sequence[str]): The head of the command line, the container runtime.
        name (str): The name of the network.
        credential_variables (Sequence[str]): The variables removed from the environment of the runtime.
        logger (Logger): The logger of the factory.
    """

    def __init__(
        self,
        runtime: Sequence[str],
        name: str,
        credential_variables: Sequence[str] = (),
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            runtime (Sequence[str]): The head of the command line, the container runtime.
            name (str): The name of the network.
            credential_variables (Sequence[str]): The variables removed from the environment of the runtime.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        super().__init__()
        self.runtime = runtime
        self.name = name
        self.credential_variables = credential_variables
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> RunnerNetwork:
        """Build a network, not yet created on the runtime.

        Returns:
            RunnerNetwork: A new network.
        """
        self.logger.debug("Creating the network %s.", self.name)
        return RunnerNetwork(self.runtime, self.name, self.credential_variables)
