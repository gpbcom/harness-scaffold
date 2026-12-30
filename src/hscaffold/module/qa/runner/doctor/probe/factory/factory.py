from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.qa.runner.doctor.probe.probe import ProxyProbe


class ProxyProbeFactory(RunnableFactory[ProxyProbe]):
    """Factory that builds the probe of one destination.

    Attributes:
        proxy_host (str): The address the proxy listens on.
        proxy_port (int): The port the proxy listens on.
        host (str): The destination host.
        port (int): The destination port.
        timeout_s (float): The time the whole exchange may take.
        logger (Logger): The logger of the factory.
    """

    def __init__(
        self,
        proxy_host: str,
        proxy_port: int,
        host: str,
        port: int,
        timeout_s: float,
        logger: Optional[Logger] = None,
    ) -> None:
        """Create the factory.

        Args:
            proxy_host (str): The address the proxy listens on.
            proxy_port (int): The port the proxy listens on.
            host (str): The destination host.
            port (int): The destination port.
            timeout_s (float): The time the whole exchange may take.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        super().__init__()
        self.proxy_host = proxy_host
        self.proxy_port = proxy_port
        self.host = host
        self.port = port
        self.timeout_s = timeout_s
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> ProxyProbe:
        """Build a probe, not yet initialised.

        Returns:
            ProxyProbe: A new probe.
        """
        self.logger.debug("Creating a probe of %s:%d.", self.host, self.port)
        return ProxyProbe(self.proxy_host, self.proxy_port, self.host, self.port, self.timeout_s)
