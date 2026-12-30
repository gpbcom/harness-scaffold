from __future__ import annotations

import asyncio
from typing import List

import httpx

from hscaffold.core.http.exchange.factory.factory import HttpExchangeFactory
from tests.core.http.exchange.exchange.stand_in_server import StandInServer


class TestConcurrency:
    def test_the_client_of_an_initialised_exchange_is_asynchronous(self) -> None:
        exchange = HttpExchangeFactory("get", "http://127.0.0.1:1/").create()

        async def opened() -> bool:
            await exchange.initialize()
            try:
                return isinstance(exchange.client, httpx.AsyncClient)
            finally:
                await exchange.close()

        assert asyncio.run(opened())

    def test_another_coroutine_runs_while_a_slow_answer_is_awaited(self) -> None:
        ticks: List[int] = []
        with StandInServer() as server:
            server.script("/slow", delay_s=0.3)
            exchange = HttpExchangeFactory("get", f"{server.url}/slow").create()

            async def tick() -> None:
                while exchange.status == 0:
                    ticks.append(len(ticks))
                    await asyncio.sleep(0.02)

            async def both() -> None:
                await asyncio.gather(exchange.execute(), tick())

            asyncio.run(both())
        assert exchange.status == 200
        assert len(ticks) >= 3
