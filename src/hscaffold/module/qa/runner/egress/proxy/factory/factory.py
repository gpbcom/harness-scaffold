from __future__ import annotations

# Standard library imports
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.qa.runner.egress.allowlist.allowlist import EgressAllowlist
from hscaffold.module.qa.runner.egress.proxy.proxy import EgressProxy


class EgressProxyFactory(RunnableFactory[EgressProxy]):
    """Factory that builds the egress proxy of one run.

    Attributes:
        allowlist (EgressAllowlist): The hosts the proxy relays.
        host (str): The address the proxy listens on.
        port (int): The port the proxy listens on, ``0`` for a free one.
        logger (Logger): The logger of the factory.
    """

    def __init__(
        self, allowlist: EgressAllowlist, host: str = "127.0.0.1", port: int = 0, logger: Optional[Logger] = None
    ) -> None:
        """Create the factory.

        Args:
            allowlist (EgressAllowlist): The hosts the proxy relays.
            host (str): The address to listen on.
            port (int): The port to listen on, ``0`` for a free one.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        super().__init__()
        self.allowlist = allowlist
        self.host = host
        self.port = port
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Publicly Exposed Methods #
    ############################

    def create(self) -> EgressProxy:
        """Build a proxy, not yet initialised.

        Returns:
            EgressProxy: A new proxy.
        """
        self.logger.debug("Creating an egress proxy on %s:%d.", self.host, self.port)
        return EgressProxy(self.allowlist, self.host, self.port)
