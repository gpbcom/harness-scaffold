from __future__ import annotations

import asyncio
import os
import signal
import sys
from pathlib import Path
from typing import List

import pytest

from hscaffold.core.runnable.asynchronous import AsyncRunnable
from hscaffold.module.adoption.screen.application.application import RunningApplication
from hscaffold.module.adoption.screen.exception import SEScreenStartError, SEScreenStartTimeoutError
from tests.module.adoption.screen.application.helpers import (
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
        return RunningApplication(command, base_url(port), folder, start_timeout_s)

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
