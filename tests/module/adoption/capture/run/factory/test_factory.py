from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.module.adoption.capture.run.factory.factory import ApplicationCaptureRunFactory
from hscaffold.module.adoption.capture.run.run import ApplicationCaptureRun
from hscaffold.module.spec.mockup.privacy.privacy import PrivacyScan
from tests.module.adoption.capture.run.run.helpers import BASE_URL, FOLDER, a_capture, a_png, a_shot
from tests.module.adoption.capture.run.stand_in_capture import StandInCapture
from tests.module.adoption.capture.run.stand_in_factory import StandInCaptureFactory


class TestApplicationCaptureRunFactory:
    def _factory(self, root: Path, capture: StandInCapture) -> ApplicationCaptureRunFactory:
        return ApplicationCaptureRunFactory(
            root,
            FOLDER,
            [a_shot("orders")],
            capture.requests,
            BASE_URL,
            factory=StandInCaptureFactory(capture),
        )

    def test_the_factory_is_a_runnable_factory(self) -> None:
        assert issubclass(ApplicationCaptureRunFactory, RunnableFactory)

    def test_create_gives_a_new_run_holding_the_given_values(self, tmp_path: Path) -> None:
        capture = a_capture(tmp_path, [a_shot("orders")], [a_png("orders")])
        factory = self._factory(tmp_path, capture)

        first = factory.create()
        second = factory.create()

        assert isinstance(first, ApplicationCaptureRun)
        assert first is not second
        assert (first.root, first.folder, first.base_url) == (tmp_path, FOLDER, BASE_URL)
        assert first.shots == [a_shot("orders")]
        assert first.requests == capture.requests
        assert first.results == []
        assert first.exit_code == ExitCode.SUCCESS
        assert first.capture is None

    def test_the_created_run_builds_its_capture_with_the_given_factory(self, tmp_path: Path) -> None:
        capture = a_capture(tmp_path, [a_shot("orders")], [a_png("orders")])
        run = self._factory(tmp_path, capture).create()

        asyncio.run(run.execute())

        assert capture.initialized_count == 1
        assert (tmp_path / a_shot("orders").path).read_bytes() == a_png("orders")

    @pytest.mark.parametrize("executable", [None, "/opt/chromium/chrome"])
    def test_without_a_factory_the_run_builds_the_capture_of_the_given_driver(
        self, tmp_path: Path, executable: Optional[str]
    ) -> None:
        requests = a_capture(tmp_path, [a_shot("orders")], [a_png("orders")]).requests
        run = ApplicationCaptureRunFactory(
            tmp_path,
            FOLDER,
            [a_shot("orders")],
            requests,
            BASE_URL,
            executable=executable,
            driver=StandInCapture,
        ).create()

        async def scenario() -> None:
            await run.initialize()
            await run.close()

        asyncio.run(scenario())

        assert isinstance(run.capture, StandInCapture)
        assert run.capture.requests == requests
        assert run.capture.settings == CaptureSettings(executable=executable, base_url=BASE_URL)
        assert isinstance(run.capture.screen, PrivacyScan)
        assert (run.capture.initialized_count, run.capture.closed_count) == (1, 1)
