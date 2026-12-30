from __future__ import annotations

# Standard library imports
import asyncio
import logging
import time
from typing import Optional, Tuple

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.qa.runner.doctor.probe.probe import ProxyProbe
from tests.module.qa.runner.doctor.probe.stand_in_proxy import StandInProxy


class TestProxyProbe:
    LOGGER_NAME = "hscaffold.module.qa.runner.doctor.probe.probe"

    @pytest.mark.parametrize(
        ("answer", "status"),
        [
            (b"HTTP/1.1 200 Connection established\r\n\r\n", 200),
            (b"HTTP/1.1 403 Forbidden\r\n\r\n", 403),
        ],
    )
    def test_the_status_of_the_answer_is_read(self, answer: bytes, status: int) -> None:
        probe, _ = asyncio.run(self._probed(answer))

        assert probe.status == status

    def test_a_connect_request_for_the_destination_is_sent(self) -> None:
        _, received = asyncio.run(self._probed(b"HTTP/1.1 200 Connection established\r\n\r\n"))

        assert received == b"CONNECT example.org:443 HTTP/1.1\r\nHost: example.org:443\r\n\r\n"

    @pytest.mark.parametrize("answer", [b"garbage\r\n", b"HTTP/1.1 OK\r\n\r\n"])
    def test_an_answer_that_is_no_status_line_gives_zero(self, answer: bytes) -> None:
        probe, _ = asyncio.run(self._probed(answer))

        assert probe.status == 0

    def test_a_closed_port_gives_zero_and_one_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        async def scenario() -> ProxyProbe:
            probe = await self._refused()
            await probe.execute()
            return probe

        with caplog.at_level(logging.WARNING, logger=self.LOGGER_NAME):
            probe = asyncio.run(scenario())

        warnings = [
            record.getMessage()
            for record in caplog.records
            if record.name == self.LOGGER_NAME and record.levelno == logging.WARNING
        ]
        assert probe.status == 0
        assert warnings == ["The probe of example.org:443 failed: ConnectionRefusedError."]

    def test_a_silent_proxy_is_given_up_after_the_timeout(self) -> None:
        started_s = time.monotonic()

        probe, _ = asyncio.run(self._probed(None, timeout_s=0.5))

        assert probe.status == 0
        assert time.monotonic() - started_s < 2.0

    def test_the_status_is_zero_before_the_probe_runs(self) -> None:
        probe = ProxyProbe("127.0.0.1", 3128, "example.org", 443, 5.0)

        assert probe.status == 0
        assert probe.writer is None

    def test_closing_a_probe_never_initialised_raises_nothing(self) -> None:
        probe = ProxyProbe("127.0.0.1", 3128, "example.org", 443, 5.0)

        asyncio.run(probe.close())

        assert probe.writer is None

    def test_closing_after_a_refused_connection_raises_nothing(self) -> None:
        async def scenario() -> ProxyProbe:
            probe = await self._refused()
            await probe.initialize()
            await probe.run()
            await probe.close()
            return probe

        probe = asyncio.run(scenario())

        assert probe.status == 0
        assert probe.writer is None

    def test_the_writer_is_closed_after_the_probe_executed(self) -> None:
        probe, _ = asyncio.run(self._probed(b"HTTP/1.1 200 Connection established\r\n\r\n"))

        assert probe.writer is not None
        assert probe.writer.is_closing()

    async def _probed(self, answer: Optional[bytes], timeout_s: float = 5.0) -> Tuple[ProxyProbe, bytes]:
        proxy = StandInProxy(answer)
        await proxy.listen()
        try:
            probe = ProxyProbe("127.0.0.1", proxy.port, "example.org", 443, timeout_s)
            await probe.execute()
        finally:
            await proxy.close()
        return probe, proxy.received

    async def _refused(self) -> ProxyProbe:
        proxy = StandInProxy()
        await proxy.listen()
        await proxy.close()
        return ProxyProbe("127.0.0.1", proxy.port, "example.org", 443, 5.0)
