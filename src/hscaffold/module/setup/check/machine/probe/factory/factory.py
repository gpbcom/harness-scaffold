from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import List, Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.setup.check.machine.probe.probe import MachineProbe


class MachineProbeFactory(RunnableFactory[MachineProbe]):
    """Factory that builds one probe of the machine check.

    Attributes:
        arguments (List[str]): The executable and its arguments.
        timeout_s (float): The seconds the program may take.
        logger (Logger): Logger instance.
    """

    def __init__(self, argv: List[str], timeout_s: float, logger: Optional[Logger] = None) -> None:
        """Create the factory.

        Args:
            argv (List[str]): The executable and its arguments.
            timeout_s (float): The seconds the program may take.
            logger (Optional[Logger]): Logger to use, a default one when ``None``.
        """
        super().__init__()
        self.arguments = list(argv)
        self.timeout_s = timeout_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> MachineProbe:
        """Build a new probe.

        Returns:
            MachineProbe: A new probe, not yet initialised.
        """
        self.logger.debug("Creating a probe for %s.", self.arguments[:1])
        return MachineProbe(self.arguments, self.timeout_s)
