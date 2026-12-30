from __future__ import annotations

import ast
import asyncio
import inspect
import os
import signal
import sys
from pathlib import Path
from typing import List, Set

import pytest

from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.module.adoption.screen.application.application import RunningApplication
from hscaffold.module.adoption.screen.application.factory.factory import RunningApplicationFactory
from hscaffold.module.adoption.screen.exception import SEScreenStartError, SEScreenStartTimeoutError
from tests.module.adoption.screen.application.helpers import (
    answering_server,
    base_url,
    exiting_source,
    folder_files,
    free_port,
    is_alive,
    is_gone,
    printed_pid,
    serving_source,
    silent_source,
    start_command,
)


class TestRunningApplication:
    def _application(self, folder: Path, source: str, start_timeout_s: int = 30) -> RunningApplication:
        port = free_port()
        command = start_command(folder, "serve.py", source, port)
        return RunningApplicationFactory(command, base_url(port), folder, start_timeout_s).create()

    def _probed(self, folder: Path, address: str) -> RunningApplication:
        return RunningApplicationFactory("never-started", address, folder, 1).create()

    def test_a_running_application_is_an_async_runnable_with_the_documented_limits(self) -> None:
        assert issubclass(RunningApplication, AsyncRunnable)
        assert RunningApplication.OUTPUT_LINES == 20
        assert RunningApplication.POLL_INTERVAL_MS == 250
        assert RunningApplication.STOP_TIMEOUT_S == 10

    @pytest.mark.parametrize("status", [200, 404, 500])
    def test_initialize_returns_once_the_address_answers_with_any_status(self, tmp_path: Path, status: int) -> None:
        application = self._application(tmp_path, serving_source(status))

        async def scenario() -> None:
            try:
                await application.initialize()
                assert application.answered is True
                assert application.pid is not None
                assert is_alive(application.pid)
                assert is_alive(await printed_pid(application, "server"))
            finally:
                await application.close()

        asyncio.run(scenario())

    def test_close_stops_the_application_and_its_child_processes(self, tmp_path: Path) -> None:
        application = self._application(tmp_path, serving_source(with_child=True))
        pids: List[int] = []

        async def scenario() -> None:
            try:
                await application.initialize()
                pids.append(await printed_pid(application, "server"))
                pids.append(await printed_pid(application, "child"))
                assert all(is_alive(pid) for pid in pids)
            finally:
                await application.close()

        asyncio.run(scenario())

        assert application.pid is not None
        assert [pid for pid in [application.pid, *pids] if not is_gone(pid)] == []
        if sys.platform != "win32":
            assert application.killed is False

    def test_run_waits_until_the_application_ends(self, tmp_path: Path) -> None:
        application = self._application(tmp_path, serving_source())

        async def scenario() -> None:
            try:
                await application.initialize()
                server = await printed_pid(application, "server")
                waiting = asyncio.create_task(application.run())
                await asyncio.sleep(0.5)
                assert not waiting.done()
                os.kill(server, signal.SIGTERM)
                await asyncio.wait_for(waiting, timeout=10)
            finally:
                await application.close()

        asyncio.run(scenario())

    def test_an_application_that_never_listens_times_out_and_leaves_no_process(self, tmp_path: Path) -> None:
        application = self._application(tmp_path, silent_source(), start_timeout_s=2)

        async def scenario() -> None:
            try:
                with pytest.raises(SEScreenStartTimeoutError) as raised:
                    await application.initialize()
                assert "serve.py" in str(raised.value)
                assert raised.value.action
                assert application.answered is False
                assert application.pid is not None
                assert is_gone(application.pid)
                assert is_gone(await printed_pid(application, "silent"))
            finally:
                await application.close()

        asyncio.run(scenario())

        lines = [line.strip() for line in application.output]
        assert len(lines) == RunningApplication.OUTPUT_LINES
        assert lines[:-1] == [f"line {number}" for number in range(11, 30)]
        assert lines[-1].startswith("silent pid ")

    def test_an_application_that_ends_before_it_answers_is_refused(self, tmp_path: Path) -> None:
        application = self._application(tmp_path, exiting_source())

        async def scenario() -> None:
            try:
                with pytest.raises(SEScreenStartError) as raised:
                    await application.initialize()
                assert "serve.py" in str(raised.value)
                assert raised.value.action
            finally:
                await application.close()

        asyncio.run(scenario())

        assert application.answered is False
        assert [line.strip() for line in application.output] == ["cannot start: no database"]

    def test_close_after_a_failed_initialize_and_a_second_close_raise_nothing(self, tmp_path: Path) -> None:
        application = self._application(tmp_path, exiting_source())

        async def scenario() -> None:
            with pytest.raises(SEScreenStartError):
                await application.initialize()
            await application.close()
            await application.close()

        asyncio.run(scenario())

    def test_close_of_an_application_never_started_raises_nothing(self, tmp_path: Path) -> None:
        application = self._application(tmp_path, serving_source())

        async def scenario() -> None:
            await application.close()
            await application.close()

        asyncio.run(scenario())

        assert application.pid is None

    def test_a_second_close_of_a_started_application_raises_nothing(self, tmp_path: Path) -> None:
        application = self._application(tmp_path, serving_source())

        async def scenario() -> None:
            try:
                await application.initialize()
            finally:
                await application.close()
            await application.close()

        asyncio.run(scenario())

    def test_the_folder_of_the_application_holds_the_same_files_after_the_run(self, tmp_path: Path) -> None:
        application = self._application(tmp_path, serving_source(with_child=True))
        before = folder_files(tmp_path)

        async def scenario() -> None:
            try:
                await application.initialize()
            finally:
                await application.close()

        asyncio.run(scenario())

        assert folder_files(tmp_path) == before

    @pytest.mark.parametrize("status", [200, 302, 404, 500])
    def test_the_probe_is_true_for_any_answer_and_follows_no_redirect(self, tmp_path: Path, status: int) -> None:
        async def scenario() -> None:
            async with answering_server(status) as (port, requests):
                application = self._probed(tmp_path, f"{base_url(port)}/health?ready=1")

                assert await application._probe(1.0) is True
                assert requests == ["GET /health?ready=1 HTTP/1.1"]

        asyncio.run(scenario())

    def test_the_probe_reads_no_proxy_variable(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        proxy = base_url(free_port())
        for name in ("HTTP_PROXY", "http_proxy", "ALL_PROXY", "all_proxy"):
            monkeypatch.setenv(name, proxy)
        for name in ("NO_PROXY", "no_proxy"):
            monkeypatch.delenv(name, raising=False)

        async def scenario() -> None:
            async with answering_server() as (port, _):
                assert await self._probed(tmp_path, base_url(port))._probe(1.0) is True

        asyncio.run(scenario())

    def test_the_probe_of_a_closed_port_is_false(self, tmp_path: Path) -> None:
        application = self._probed(tmp_path, base_url(free_port()))

        async def scenario() -> None:
            assert await application._probe(1.0) is False

        asyncio.run(scenario())

    def test_the_probe_of_an_ftp_address_is_false_and_sends_nothing(self, tmp_path: Path) -> None:
        async def scenario() -> None:
            async with answering_server() as (port, requests):
                assert await self._probed(tmp_path, f"ftp://127.0.0.1:{port}")._probe(1.0) is False
                assert requests == []

        asyncio.run(scenario())

    @pytest.mark.parametrize("address", ["", "127.0.0.1", "http://", "http:///health", "http://:8000"])
    def test_the_probe_of_an_address_without_a_host_is_false(self, tmp_path: Path, address: str) -> None:
        application = self._probed(tmp_path, address)

        async def scenario() -> None:
            assert await application._probe(1.0) is False

        asyncio.run(scenario())

    def test_other_coroutines_run_while_the_probe_awaits_a_slow_answer(self, tmp_path: Path) -> None:
        async def scenario() -> None:
            async with answering_server(delay_s=0.5) as (port, _):
                application = self._probed(tmp_path, base_url(port))
                answered = asyncio.Event()

                async def probe() -> bool:
                    try:
                        return await application._probe(2.0)
                    finally:
                        answered.set()

                async def ticker() -> int:
                    ticks = 0
                    while not answered.is_set():
                        ticks += 1
                        await asyncio.sleep(0.05)
                    return ticks

                result, ticks = await asyncio.gather(probe(), ticker())

                assert result is True
                assert ticks >= 3

        asyncio.run(scenario())

    def test_the_application_sends_no_request_through_a_thread_or_the_standard_library_client(self) -> None:
        source = Path(inspect.getfile(RunningApplication)).read_text(encoding="utf-8")
        imported: Set[str] = set()
        called: Set[str] = set()
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.Import):
                imported.update(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                imported.update(f"{node.module}.{alias.name}" for alias in node.names)
                imported.add(str(node.module))
            elif isinstance(node, ast.Attribute):
                called.add(node.attr)
            elif isinstance(node, ast.Name):
                called.add(node.id)

        assert imported.isdisjoint({"http.client", "urllib.request"})
        assert "to_thread" not in called
