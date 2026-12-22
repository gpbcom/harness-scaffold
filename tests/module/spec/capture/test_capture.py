from __future__ import annotations

import asyncio
from typing import List

import pytest

from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.module.spec.capture.capture import Capture
from hscaffold.module.spec.capture.exception import (
    SECaptureError,
    SECaptureRefusedError,
    SECaptureTimeoutError,
    SECaptureUnavailableError,
)
from tests.module.spec.capture.stand_in_capture import StandInCapture


class TestCapture:
    def _request(self, screen: str, index: int = 0) -> CaptureRequest:
        return CaptureRequest(
            interface="backoffice",
            kind=InterfaceKind.WEB,
            engine=InterfaceEngine("browser"),
            origin=CaptureOrigin("mock-up"),
            target="page.html",
            screen=screen,
            state="normal",
            device=DeviceConfig.model_validate({"name": "desktop"}),
            theme="light",
            locale="en-US",
            timezone="UTC",
            clock="2026-01-01T00:00:00Z",
            output=f"out/{index}.png",
            timeout_s=5,
        )

    def _requests(self, screens: List[str]) -> List[CaptureRequest]:
        return [self._request(screen, index) for index, screen in enumerate(screens)]

    def test_the_interface_is_version_one_point_zero(self) -> None:
        assert (Capture.VERSION_MAJOR, Capture.VERSION_MINOR) == (1, 0)

    def test_a_new_capture_holds_its_requests_and_no_outcome(self) -> None:
        requests = self._requests(["a", "b"])
        capture = StandInCapture(requests, limit=2)
        assert capture.requests == requests
        assert capture.limit == 2
        assert capture.outcomes == []

    def test_the_limit_is_one_by_default(self) -> None:
        assert StandInCapture([]).limit == 1

    def test_the_interface_cannot_be_built_without_its_operations(self) -> None:
        with pytest.raises(TypeError):
            Capture([])  # type: ignore[abstract]

    def test_run_gives_one_result_per_request_in_order(self) -> None:
        requests = self._requests(["a", "b", "c"])
        capture = StandInCapture(requests)
        asyncio.run(capture.execute())
        assert len(capture.outcomes) == 3
        assert all(isinstance(outcome, CaptureResult) for outcome in capture.outcomes)
        assert [outcome.output for outcome in capture.outcomes if isinstance(outcome, CaptureResult)] == [
            "out/0.png",
            "out/1.png",
            "out/2.png",
        ]

    def test_a_capture_error_is_kept_in_place_and_the_run_goes_on(self) -> None:
        capture = StandInCapture(self._requests(["a", "SECaptureTimeoutError", "c"]))
        asyncio.run(capture.execute())
        assert isinstance(capture.outcomes[0], CaptureResult)
        assert isinstance(capture.outcomes[1], SECaptureTimeoutError)
        assert isinstance(capture.outcomes[2], CaptureResult)

    def test_every_capture_error_is_kept_as_an_outcome(self) -> None:
        capture = StandInCapture(self._requests(["SECaptureRefusedError", "SECaptureTimeoutError"]))
        asyncio.run(capture.execute())
        assert isinstance(capture.outcomes[0], SECaptureRefusedError)
        assert isinstance(capture.outcomes[1], SECaptureError)

    def test_outcomes_keep_the_order_of_the_requests_when_a_capture_is_slow(self) -> None:
        capture = StandInCapture(self._requests(["slow", "b", "c"]), limit=3)
        asyncio.run(capture.execute())
        assert [outcome.output for outcome in capture.outcomes if isinstance(outcome, CaptureResult)] == [
            "out/0.png",
            "out/1.png",
            "out/2.png",
        ]

    def test_an_unavailable_capture_is_never_caught(self) -> None:
        capture = StandInCapture(self._requests(["a", "SECaptureUnavailableError", "c"]))
        with pytest.raises(SECaptureUnavailableError):
            asyncio.run(capture.run())

    def test_a_limit_of_one_runs_one_capture_at_a_time(self) -> None:
        capture = StandInCapture(self._requests(["a", "b", "c", "d"]), limit=1)
        asyncio.run(capture.run())
        assert capture.peak == 1

    def test_a_limit_of_two_runs_two_captures_at_once(self) -> None:
        capture = StandInCapture(self._requests(["a", "b", "c", "d"]), limit=2)
        asyncio.run(capture.run())
        assert capture.peak == 2
