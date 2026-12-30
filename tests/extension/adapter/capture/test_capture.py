from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

import pytest

from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureError,
    SECaptureRefusedError,
    SECaptureTimeoutError,
    SECaptureUnavailableError,
    SECaptureUnsupportedInterfaceError,
)
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.module.spec.mockup.privacy.privacy import PrivacyScan
from tests.extension.adapter.capture.stand_in_capture import StandInCapture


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

    def _outputs(self, capture: Capture) -> List[str]:
        return [outcome.output for outcome in capture.outcomes if isinstance(outcome, CaptureResult)]

    def test_the_interface_the_registry_reads_is_the_major_version_one(self) -> None:
        assert Capture.INTERFACE_VERSION == "1"

    def test_the_interface_is_version_one_point_one(self) -> None:
        assert (Capture.VERSION_MAJOR, Capture.VERSION_MINOR) == (1, 1)

    def test_a_mock_up_is_given_thirty_seconds_to_open_by_default(self) -> None:
        assert Capture.INSPECT_TIMEOUT_S == 30

    def test_a_new_capture_holds_its_requests_and_no_outcome(self) -> None:
        requests = self._requests(["a", "b"])
        capture = StandInCapture(requests)
        assert capture.requests == requests
        assert capture.outcomes == []

    def test_the_default_settings_are_used_when_none_is_given(self) -> None:
        capture = StandInCapture([])
        assert capture.settings == CaptureSettings()
        assert capture.limit == 1
        assert capture.screen is None

    def test_the_settings_given_are_kept_and_give_the_limit(self) -> None:
        settings = CaptureSettings(limit=3, base_url="http://localhost:8000")
        capture = StandInCapture([], settings)
        assert capture.settings == settings
        assert capture.limit == 3

    def test_the_content_screen_given_is_kept(self) -> None:
        screen = PrivacyScan()
        assert StandInCapture([], screen=screen).screen is screen

    def test_the_interface_cannot_be_built_without_its_operations(self) -> None:
        with pytest.raises(TypeError):
            Capture([])  # type: ignore[abstract]

    def test_run_gives_one_result_per_request_in_order(self) -> None:
        capture = StandInCapture(self._requests(["a", "b", "c"]))
        asyncio.run(capture.execute())
        assert len(capture.outcomes) == 3
        assert self._outputs(capture) == ["out/0.png", "out/1.png", "out/2.png"]

    def test_outcomes_keep_the_order_of_the_requests_when_a_capture_is_slow(self) -> None:
        capture = StandInCapture(self._requests(["slow", "b", "c"]), CaptureSettings(limit=3))
        asyncio.run(capture.execute())
        assert self._outputs(capture) == ["out/0.png", "out/1.png", "out/2.png"]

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

    def test_an_unavailable_capture_is_raised_and_ends_the_run(self) -> None:
        capture = StandInCapture(self._requests(["a", "SECaptureUnavailableError", "c"]))
        with pytest.raises(SECaptureUnavailableError):
            asyncio.run(capture.run())

    @pytest.mark.parametrize("limit", [1, 2, 3])
    def test_at_most_limit_captures_run_at_once(self, limit: int) -> None:
        capture = StandInCapture(self._requests(["a", "b", "c", "d"]), CaptureSettings(limit=limit))
        asyncio.run(capture.run())
        assert capture.peak == limit

    def test_a_driver_that_does_not_inspect_mock_ups_refuses_to(self) -> None:
        with pytest.raises(SECaptureUnsupportedInterfaceError):
            asyncio.run(StandInCapture([]).inspect(Path("page.html")))
