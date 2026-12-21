from __future__ import annotations

import asyncio
import logging
import socket
from pathlib import Path
from typing import Awaitable, Callable, Iterator, List, Tuple, TypeVar

import pytest

from hscaffold.module.qa.runner.egress.allowlist.allowlist import EgressAllowlist
from hscaffold.module.qa.runner.egress.proxy.factory.factory import EgressProxyFactory
from hscaffold.module.qa.runner.egress.proxy.proxy import EgressProxy
from tests.e2e.qa.runner.egress.stand_in_server import StandInServer

ResultT = TypeVar("ResultT")


class TestEgressProxy:
    @pytest.fixture
    def stand_in(self) -> Iterator[StandInServer]:
        server = StandInServer()
        server.start()
        yield server
        server.stop()

    def _allowlist(self, tmp_path: Path, entries: List[str]) -> EgressAllowlist:
        path = tmp_path / "allowlist.txt"
        path.write_text("\n".join(entries) + "\n", encoding="utf-8")
        return EgressAllowlist(path)

    def _closed_port(self) -> int:
        probe = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
        probe.close()
        return port

    def test_a_connect_to_an_allowed_host_reaches_the_stand_in(self, tmp_path: Path, stand_in: StandInServer) -> None:
        target = f"127.0.0.1:{stand_in.port}"
        allowlist = self._allowlist(tmp_path, [target])

        async def work(proxy: EgressProxy) -> Tuple[bytes, bytes]:
            request = f"CONNECT {target} HTTP/1.1\r\nHost: {target}\r\n\r\n".encode()
            return await self._exchange(proxy, request, b"GET / HTTP/1.1\r\nHost: x\r\n\r\n")

        head, body = asyncio.run(self._with_proxy(allowlist, work))
        assert head.startswith(b"HTTP/1.1 200")
        assert body.startswith(b"HTTP/1.1 200 OK")

    def test_an_absolute_form_request_is_forwarded(self, tmp_path: Path, stand_in: StandInServer) -> None:
        target = f"127.0.0.1:{stand_in.port}"
        allowlist = self._allowlist(tmp_path, [target])

        async def work(proxy: EgressProxy) -> Tuple[bytes, bytes]:
            request = f"GET http://{target}/ HTTP/1.1\r\nHost: {target}\r\n\r\n".encode()
            reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
            writer.write(request)
            await writer.drain()
            data = await asyncio.wait_for(reader.read(65536), timeout=10)
            writer.close()
            return data, b""

        data, _ = asyncio.run(self._with_proxy(allowlist, work))
        assert data.startswith(b"HTTP/1.1 200")

    def test_a_connect_to_an_unlisted_host_is_refused_and_logged(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        allowlist = self._allowlist(tmp_path, ["127.0.0.1:9"])
        refused: List[str] = []

        async def work(proxy: EgressProxy) -> Tuple[bytes, bytes]:
            result = await self._exchange(proxy, b"CONNECT example.org:443 HTTP/1.1\r\nHost: example.org:443\r\n\r\n")
            refused.extend(proxy.refused)
            return result

        with caplog.at_level(logging.WARNING):
            head, _ = asyncio.run(self._with_proxy(allowlist, work))
        assert head.startswith(b"HTTP/1.1 403")
        assert refused == ["example.org:443"]
        assert any(
            record.levelno == logging.WARNING and "example.org:443" in record.getMessage() for record in caplog.records
        )

    def test_an_allowed_but_closed_port_gets_a_bad_gateway(self, tmp_path: Path) -> None:
        target = f"127.0.0.1:{self._closed_port()}"
        allowlist = self._allowlist(tmp_path, [target])

        async def work(proxy: EgressProxy) -> Tuple[bytes, bytes]:
            return await self._exchange(proxy, f"CONNECT {target} HTTP/1.1\r\nHost: {target}\r\n\r\n".encode())

        head, _ = asyncio.run(self._with_proxy(allowlist, work))
        assert head.startswith(b"HTTP/1.1 502")

    def test_closing_before_initialising_raises_nothing(self, tmp_path: Path) -> None:
        proxy = EgressProxyFactory(self._allowlist(tmp_path, ["127.0.0.1"])).create()
        asyncio.run(proxy.close())

    def test_the_address_names_the_bound_port(self, tmp_path: Path) -> None:
        allowlist = self._allowlist(tmp_path, ["127.0.0.1"])

        async def work(proxy: EgressProxy) -> Tuple[str, int]:
            return proxy.address, proxy.port

        address, port = asyncio.run(self._with_proxy(allowlist, work))
        assert port > 0
        assert address == f"http://127.0.0.1:{port}"

    async def _with_proxy(
        self, allowlist: EgressAllowlist, work: Callable[[EgressProxy], Awaitable[ResultT]]
    ) -> ResultT:
        proxy = EgressProxyFactory(allowlist).create()
        await proxy.initialize()
        serving = asyncio.create_task(proxy.run())
        try:
            return await asyncio.wait_for(work(proxy), timeout=15)
        finally:
            await proxy.close()
            await asyncio.wait_for(serving, timeout=15)

    async def _exchange(self, proxy: EgressProxy, request: bytes, then: bytes = b"") -> Tuple[bytes, bytes]:
        reader, writer = await asyncio.open_connection("127.0.0.1", proxy.port)
        writer.write(request)
        await writer.drain()
        head = await reader.readuntil(b"\r\n\r\n")
        tunnelled = b""
        if then:
            writer.write(then)
            await writer.drain()
            tunnelled = await asyncio.wait_for(reader.read(65536), timeout=10)
        writer.close()
        return head, tunnelled
