from __future__ import annotations

# Standard library imports
import asyncio
from typing import List, Optional


class StandInProxy:
    """A real local server that stands in for the egress proxy and answers one scripted line.

    It records the request head it receives. With no answer it stays silent until the connection closes.
    """

    def __init__(self, answer: Optional[bytes] = None) -> None:
        self.answer = answer
        self.received = b""
        self.port = 0
        self.server: Optional[asyncio.Server] = None
        self.writers: List[asyncio.StreamWriter] = []

    async def _serve(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        self.writers.append(writer)
        self.received = await reader.readuntil(b"\r\n\r\n")
        if self.answer is None:
            await reader.read()
        else:
            writer.write(self.answer)
            await writer.drain()
        writer.close()

    async def listen(self) -> None:
        self.server = await asyncio.start_server(self._serve, "127.0.0.1", 0)
        self.port = self.server.sockets[0].getsockname()[1]

    async def close(self) -> None:
        if self.server is None:
            return
        self.server.close()
        for writer in self.writers:
            writer.close()
        await self.server.wait_closed()
