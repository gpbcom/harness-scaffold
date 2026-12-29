from __future__ import annotations

# Standard library imports
import asyncio
import json
import sys
from asyncio.subprocess import PIPE, Process
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue


class McpStdioClient:
    """A stand-in MCP client: it runs ``hscaffold mcp serve`` and speaks JSON-RPC 2.0 to it, one message per line.

    It does not use the MCP library, so it stands in for any client.
    """

    COMMAND: ClassVar[Tuple[str, ...]] = (
        sys.executable,
        "-c",
        "from hscaffold.command.hscaffold import HscaffoldCommand; HscaffoldCommand.main()",
        "mcp",
        "serve",
    )
    PROTOCOL_VERSION: ClassVar[str] = "2025-06-18"
    ANSWER_TIMEOUT_S: ClassVar[int] = 60
    LINE_BYTES_MAX: ClassVar[int] = 4 * 1024 * 1024

    def __init__(self, project: Path, environment: Dict[str, str]) -> None:
        self.project = project
        self.environment = environment
        self.process: Optional[Process] = None
        self.errors: Optional[asyncio.Task[bytes]] = None
        self.lines: List[bytes] = []
        self.stderr = b""
        self.requests = 0

    def messages(self) -> List[JsonValue]:
        """Every line the server wrote on its standard output, each parsed as JSON."""
        return [json.loads(line) for line in self.lines]

    async def start(self) -> None:
        self.process = await asyncio.create_subprocess_exec(
            *self.COMMAND,
            cwd=self.project,
            env=self.environment,
            stdin=PIPE,
            stdout=PIPE,
            stderr=PIPE,
            limit=self.LINE_BYTES_MAX,
        )
        assert self.process.stderr is not None
        self.errors = asyncio.create_task(self.process.stderr.read())

    async def send(self, message: Dict[str, JsonValue]) -> None:
        assert self.process is not None
        assert self.process.stdin is not None
        self.process.stdin.write(json.dumps({"jsonrpc": "2.0", **message}).encode("utf-8") + b"\n")
        await self.process.stdin.drain()

    async def request(self, method: str, params: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        """Send one request and give the result of its response, skipping the notifications."""
        assert self.process is not None
        assert self.process.stdout is not None
        self.requests += 1
        await self.send({"id": self.requests, "method": method, "params": params})
        while True:
            line = await asyncio.wait_for(self.process.stdout.readline(), self.ANSWER_TIMEOUT_S)
            if not line:
                await self.close()
                raise AssertionError(f"The server ended without answering {method}: {self.stderr.decode('utf-8')}")
            self.lines.append(line)
            message = json.loads(line)
            if message.get("id") == self.requests:
                assert "result" in message, message
                return message["result"]

    async def initialize(self) -> None:
        await self.request(
            "initialize",
            {
                "protocolVersion": self.PROTOCOL_VERSION,
                "capabilities": {},
                "clientInfo": {"name": "stand-in", "version": "1.0"},
            },
        )
        await self.send({"method": "notifications/initialized"})

    async def call_tool(self, name: str, arguments: Dict[str, JsonValue]) -> Dict[str, JsonValue]:
        return await self.request("tools/call", {"name": name, "arguments": arguments})

    async def close(self) -> int:
        """Close the input of the server, read what is left of its output and give its exit code."""
        assert self.process is not None
        assert self.process.stdin is not None
        assert self.process.stdout is not None
        self.process.stdin.close()
        try:
            rest = await asyncio.wait_for(self.process.stdout.read(), self.ANSWER_TIMEOUT_S)
            self.lines.extend(rest.splitlines())
            code = await asyncio.wait_for(self.process.wait(), self.ANSWER_TIMEOUT_S)
        finally:
            if self.process.returncode is None:
                self.process.kill()
                await self.process.wait()
        if self.errors is not None:
            self.stderr = await self.errors
        return code

    async def converse(self, calls: List[Tuple[str, Dict[str, JsonValue]]]) -> List[Dict[str, JsonValue]]:
        """Initialise a new server, call each tool, close the server and give the results in the order of the calls."""
        await self.start()
        await self.initialize()
        results = [await self.call_tool(name, arguments) for name, arguments in calls]
        assert await self.close() == 0, self.stderr.decode("utf-8")
        return results
