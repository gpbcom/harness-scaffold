from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.module.adoption.screen.application.application import RunningApplication
from hscaffold.module.adoption.screen.application.factory.factory import RunningApplicationFactory
from hscaffold.module.adoption.screen.exception import SEScreenStartTimeoutError
from tests.module.adoption.screen.application.helpers import (
    base_url,
    free_port,
    serving_source,
    silent_source,
    start_command,
)


class TestRunningApplicationFactory:
    def _factory(self, folder: Path, source: str, start_timeout_s: int = 30) -> RunningApplicationFactory:
        port = free_port()
        command = start_command(folder, "serve.py", source, port)
        return RunningApplicationFactory(command, base_url(port), folder, start_timeout_s)

    def test_the_factory_is_a_runnable_factory(self) -> None:
        assert issubclass(RunningApplicationFactory, RunnableFactory)

    def test_create_gives_a_new_application_not_started(self, tmp_path: Path) -> None:
        factory = self._factory(tmp_path, serving_source())

        first = factory.create()
        second = factory.create()

        assert isinstance(first, RunningApplication)
        assert first is not second
        assert first.pid is None
        assert first.answered is False
        assert first.output == []

    def test_the_created_application_has_the_command_address_and_folder_given(self, tmp_path: Path) -> None:
        application = self._factory(tmp_path, serving_source()).create()

        async def scenario() -> None:
            try:
                await application.initialize()
                assert application.answered is True
            finally:
                await application.close()

        asyncio.run(scenario())

    def test_the_created_application_has_the_time_out_given(self, tmp_path: Path) -> None:
        application = self._factory(tmp_path, silent_source(), start_timeout_s=2).create()

        async def scenario() -> None:
            try:
                with pytest.raises(SEScreenStartTimeoutError):
                    await asyncio.wait_for(application.initialize(), timeout=20)
            finally:
                await application.close()

        asyncio.run(scenario())
