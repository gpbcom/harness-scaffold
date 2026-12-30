from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import Optional

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable


class ProxyProbe(AsyncRunnable):
    """One ``CONNECT`` sent through the egress proxy, and the status it got.

    Attributes:
        proxy_host (str): The address the proxy listens on.
        proxy_port (int): The port the proxy listens on.
        host (str): The destination host.
        port (int): The destination port.
        timeout_s (float): The time the whole exchange may take.
        status (int): The status code of the answer, ``0`` until a status line is read.
        writer (Optional[asyncio.StreamWriter]): The stream to the proxy, ``None`` until connected.
        logger (Logger): The logger of the probe.

    Notes:
        - One timeout covers the connection, the write and the read.
        - ``close`` is safe after a failed connection.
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
        """Create the probe.

        Args:
            proxy_host (str): The address the proxy listens on.
            proxy_port (int): The port the proxy listens on.
            host (str): The destination host.
            port (int): The destination port.
            timeout_s (float): The time the whole exchange may take.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        super().__init__()
        self.logger = logger if logger else getLogger(__name__)
        self.proxy_host = proxy_host
        self.proxy_port = proxy_port
        self.host = host
        self.port = port
        self.timeout_s = timeout_s
        self.status = 0
        self.writer: Optional[asyncio.StreamWriter] = None

    ############################
    # Internal Helpers Methods #
    ############################

    async def _exchange(self) -> int:
        """Send a ``CONNECT`` through the proxy and read the status of the answer.

        Returns:
            int: The status code, or ``0`` when the answer is not an HTTP status line.
        """
        self.logger.debug(
            "Sending a CONNECT to %s:%d through %s.",
            self.host,
            self.port,
            f"http://{self.proxy_host}:{self.proxy_port}",
        )
        reader, self.writer = await asyncio.open_connection(self.proxy_host, self.proxy_port)
        request = f"CONNECT {self.host}:{self.port} HTTP/1.1\r\nHost: {self.host}:{self.port}\r\n\r\n"
        self.writer.write(request.encode("ascii"))
        await self.writer.drain()
        line = (await reader.readline()).decode("ascii", errors="replace").split()
        if len(line) > 1 and line[1].isdigit():
            return int(line[1])
        return 0

    ############################
    # Publicly Exposed Methods #
    ############################

    async def initialize(self) -> None:
        """Forget the status of an earlier run."""
        self.status = 0
        self.logger.debug("The probe of %s:%d is ready.", self.host, self.port)

    async def run(self) -> None:
        """Probe the destination through the proxy, within the probe timeout.

        Notes:
            - The status stays ``0`` when nothing usable came back in time.
        """
        try:
            self.status = await asyncio.wait_for(self._exchange(), self.timeout_s)
        except (TimeoutError, OSError) as error:
            self.logger.warning("The probe of %s:%d failed: %s.", self.host, self.port, type(error).__name__)
            return
        self.logger.debug("The probe of %s:%d got %d.", self.host, self.port, self.status)

    async def close(self) -> None:
        """Close the stream to the proxy, when one is open."""
        if self.writer is None or self.writer.is_closing():
            self.logger.debug("The probe of %s:%d has no open stream.", self.host, self.port)
            return
        self.writer.close()
        self.logger.debug("Closed the stream of the probe of %s:%d.", self.host, self.port)
