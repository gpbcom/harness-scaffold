from __future__ import annotations

# Standard library imports
import asyncio
from logging import Logger, getLogger
from typing import ClassVar, List, Optional, Set, Tuple
from urllib.parse import urlsplit

# First-party imports
from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.module.qa.runner.egress.allowlist.allowlist import EgressAllowlist
from hscaffold.module.qa.runner.exception import SEQaRunnerEgressFailed


class EgressProxy(AsyncRunnable):
    """An HTTP proxy that relays the hosts of the allowlist and refuses every other with a 403.

    Attributes:
        REFUSED_STATUS (ClassVar[int]): The status of a refused destination.
        ESTABLISHED_STATUS (ClassVar[int]): The status of an open tunnel.
        UNREACHABLE_STATUS (ClassVar[int]): The status of an origin that cannot be reached.
        BAD_REQUEST_STATUS (ClassVar[int]): The status of a request head that cannot be understood.
        HEAD_LIMIT_B (ClassVar[int]): The largest request head read, in bytes.
        CHUNK_B (ClassVar[int]): The size of one relayed read, in bytes.
        allowlist (EgressAllowlist): The hosts the proxy relays.
        host (str): The address the proxy listens on.
        port (int): The port the proxy listens on, the bound one after ``initialize``.
        allowed (List[str]): Each ``host:port`` relayed, in order.
        refused (List[str]): Each ``host:port`` refused, in order.
        stopped (asyncio.Event): Set by ``close`` to end ``run``.
        server (Optional[asyncio.Server]): The listening server, ``None`` when not listening.
        tasks (Set[asyncio.Task[None]]): The connection tasks still open.
        logger (Logger): The logger of the proxy.
    """

    REFUSED_STATUS: ClassVar[int] = 403
    ESTABLISHED_STATUS: ClassVar[int] = 200
    UNREACHABLE_STATUS: ClassVar[int] = 502
    BAD_REQUEST_STATUS: ClassVar[int] = 400
    HEAD_LIMIT_B: ClassVar[int] = 65536
    CHUNK_B: ClassVar[int] = 65536

    def __init__(
        self, allowlist: EgressAllowlist, host: str = "127.0.0.1", port: int = 0, logger: Optional[Logger] = None
    ) -> None:
        """Create the proxy.

        Args:
            allowlist (EgressAllowlist): The hosts to relay.
            host (str): The address to listen on.
            port (int): The port to listen on, ``0`` for a free one.
            logger (Optional[Logger]): The logger, or ``None`` for the module's own.
        """
        super().__init__()
        self.allowlist = allowlist
        self.host = host
        self.port = port
        self.allowed: List[str] = []
        self.refused: List[str] = []
        self.stopped = asyncio.Event()
        self.server: Optional[asyncio.Server] = None
        self.tasks: Set[asyncio.Task[None]] = set()
        self.logger = logger if logger else getLogger(__name__)

    ############################
    # Internal Helpers Methods #
    ############################

    def _status_line(self, status: int) -> bytes:
        """Build a bodyless answer.

        Args:
            status (int): The status code.

        Returns:
            bytes: The answer, ended by an empty line.
        """
        reasons = {
            self.ESTABLISHED_STATUS: "Connection established",
            self.REFUSED_STATUS: "Forbidden",
            self.UNREACHABLE_STATUS: "Bad Gateway",
            self.BAD_REQUEST_STATUS: "Bad Request",
        }
        self.logger.debug("Building the %d answer.", status)
        return f"HTTP/1.1 {status} {reasons[status]}\r\n\r\n".encode("ascii")

    def _split(self, text: str, default_port: int) -> Optional[Tuple[str, int]]:
        """Split a ``host:port`` text.

        Args:
            text (str): The text.
            default_port (int): The port when the text holds none.

        Returns:
            Optional[Tuple[str, int]]: The host and port, or ``None`` when the text is invalid.
        """
        host, separator, port = text.rpartition(":")
        if not separator:
            host, port = text, str(default_port)
        if not host or not port.isdigit():
            self.logger.debug("Cannot read the destination %r.", text)
            return None
        return host.strip("[]").lower(), int(port)

    def _destination(self, head: bytes) -> Optional[Tuple[str, str, int, bytes]]:
        """Read the destination of a request head.

        Args:
            head (bytes): The request head.

        Returns:
            Optional[Tuple[str, str, int, bytes]]: The method, host, port and head to forward, or ``None`` when the
                head is invalid.
        """
        line, separator, rest = head.partition(b"\r\n")
        parts = line.decode("latin-1").split()
        if len(parts) != 3:
            self.logger.debug("The request line has %d parts.", len(parts))
            return None
        method, target, version = parts
        if method.upper() == "CONNECT":
            found = self._split(target, 443)
            return (method, found[0], found[1], b"") if found else None
        split = urlsplit(target)
        if split.scheme.lower() != "http" or not split.hostname:
            return None
        path = split.path or "/"
        path = f"{path}?{split.query}" if split.query else path
        forwarded = f"{method} {path} {version}".encode("latin-1") + separator + rest
        return method, split.hostname.lower(), split.port or 80, forwarded

    async def _pipe(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        """Copy one direction of a tunnel until it ends.

        Args:
            reader (asyncio.StreamReader): The source.
            writer (asyncio.StreamWriter): The sink, closed when the source ends.
        """
        try:
            while True:
                data = await reader.read(self.CHUNK_B)
                if not data:
                    break
                writer.write(data)
                await writer.drain()
        except (ConnectionError, OSError) as error:
            self.logger.debug("A tunnel ended on %s.", type(error).__name__)
        finally:
            writer.close()

    async def _relay(
        self,
        client: Tuple[asyncio.StreamReader, asyncio.StreamWriter],
        origin: Tuple[asyncio.StreamReader, asyncio.StreamWriter],
    ) -> None:
        """Relay both ways between the client and the origin, until both ends close.

        Args:
            client (Tuple[asyncio.StreamReader, asyncio.StreamWriter]): The client's streams.
            origin (Tuple[asyncio.StreamReader, asyncio.StreamWriter]): The origin's streams.
        """
        await asyncio.gather(self._pipe(client[0], origin[1]), self._pipe(origin[0], client[1]))

    async def _answer(self, writer: asyncio.StreamWriter, status: int) -> None:
        """Send a bodyless answer, ignoring a client that has gone.

        Args:
            writer (asyncio.StreamWriter): The client's writer.
            status (int): The status code.
        """
        try:
            writer.write(self._status_line(status))
            await writer.drain()
        except (ConnectionError, OSError) as error:
            self.logger.debug("The client left before the answer: %s.", type(error).__name__)

    async def _serve(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        """Serve one connection: read its head, decide, then relay or refuse.

        Args:
            reader (asyncio.StreamReader): The client's reader.
            writer (asyncio.StreamWriter): The client's writer.
        """
        try:
            head = await reader.readuntil(b"\r\n\r\n")
        except (asyncio.IncompleteReadError, asyncio.LimitOverrunError, ConnectionError) as error:
            self.logger.debug("No usable request head: %s.", type(error).__name__)
            writer.close()
            return
        found = self._destination(head)
        if found is None:
            self.logger.warning("Refused a request that names no destination.")
            await self._answer(writer, self.BAD_REQUEST_STATUS)
            writer.close()
            return
        method, host, port, forwarded = found
        target = f"{host}:{port}"
        if not self.allowlist.allows(host, port):
            self.refused.append(target)
            self.logger.warning("Refused egress to %s.", target)
            await self._answer(writer, self.REFUSED_STATUS)
            writer.close()
            return
        try:
            origin = await asyncio.open_connection(host, port)
        except OSError as error:
            self.logger.warning("Cannot reach %s: %s.", target, type(error).__name__)
            await self._answer(writer, self.UNREACHABLE_STATUS)
            writer.close()
            return
        self.allowed.append(target)
        self.logger.info("Relaying egress to %s.", target)
        if method.upper() == "CONNECT":
            await self._answer(writer, self.ESTABLISHED_STATUS)
        else:
            origin[1].write(forwarded)
        await self._relay((reader, writer), origin)

    async def _handle(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        """Track the task of one connection and serve it.

        Args:
            reader (asyncio.StreamReader): The client's reader.
            writer (asyncio.StreamWriter): The client's writer.
        """
        task = asyncio.current_task()
        if task is not None:
            self.tasks.add(task)
        try:
            await self._serve(reader, writer)
        finally:
            writer.close()
            self.logger.debug("Closed one connection.")
            if task is not None:
                self.tasks.discard(task)

    ############################
    # Publicly Exposed Methods #
    ############################

    @property
    def address(self) -> str:
        """Return the address clients use as their proxy.

        Returns:
            str: ``http://host:port``.
        """
        return f"http://{self.host}:{self.port}"

    async def initialize(self) -> None:
        """Listen, so that the proxy is already serving when this returns.

        Raises:
            SEQaRunnerEgressFailed: If the proxy cannot listen.
        """
        try:
            self.server = await asyncio.start_server(self._handle, self.host, self.port, limit=self.HEAD_LIMIT_B)
        except OSError as error:
            self.logger.error("Cannot listen on %s:%d: %s.", self.host, self.port, type(error).__name__)
            raise SEQaRunnerEgressFailed(
                f"Cannot listen on {self.host}:{self.port}.",
                "Free the port or choose another one.",
            ) from error
        self.port = int(self.server.sockets[0].getsockname()[1])
        self.logger.info("Egress proxy listening on %s.", self.address)

    async def run(self) -> None:
        """Serve until ``close`` is called."""
        self.logger.debug("Serving egress requests.")
        await self.stopped.wait()

    async def close(self) -> None:
        """Stop listening and drop the open tunnels, safely at any point."""
        self.stopped.set()
        if self.server is not None:
            self.server.close()
            self.server = None
        tasks = list(self.tasks)
        for task in tasks:
            task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
        self.logger.debug("Closed the egress proxy with %d tunnels dropped.", len(tasks))
