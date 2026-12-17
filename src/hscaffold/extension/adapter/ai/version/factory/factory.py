from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.extension.adapter.ai.version.probe import ToolVersionProbe


class ToolVersionProbeFactory(RunnableFactory[ToolVersionProbe]):
    """Factory that builds the probe of an AI coding tool's version.

    Attributes:
        executable (str): The resolved executable of the tool.
        option (str): The option that prints the version.
        timeout_s (float): The time allowed to read the version, in seconds.
        logger (Logger): Logger instance.
    """

    def __init__(self, executable: str, option: str, timeout_s: float, logger: Optional[Logger] = None) -> None:
        """Create the factory.

        Args:
            executable (str): The resolved executable of the tool.
            option (str): The option that prints the version.
            timeout_s (float): The time allowed to read the version, in seconds.
            logger (Optional[Logger]): Logger to use. A logger named after the module is created when omitted.
        """
        super().__init__()
        self.executable = executable
        self.option = option
        self.timeout_s = timeout_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> ToolVersionProbe:
        """Build a new version probe.

        Returns:
            ToolVersionProbe: A new probe, not yet initialised.
        """
        self.logger.debug("Creating a version probe with %s.", self.option)
        return ToolVersionProbe(self.executable, self.option, self.timeout_s)
