from __future__ import annotations

# First-party imports
from hscaffold.core.runnable.factory.factory import RunnableFactory
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.module.spec.capture.factory.factory import CaptureFactory
from hscaffold.module.spec.mockup.privacy.privacy import PrivacyScan
from tests.module.spec.capture.stand_in_capture import StandInCapture


class TestCaptureFactory:
    def _request(self) -> CaptureRequest:
        return CaptureRequest(
            interface="backoffice",
            kind=InterfaceKind.WEB,
            engine=InterfaceEngine("browser"),
            origin=CaptureOrigin("mock-up"),
            target="page.html",
            screen="home",
            state="normal",
            device=DeviceConfig.model_validate({"name": "desktop"}),
            theme="light",
            locale="en-US",
            timezone="UTC",
            clock="2026-01-01T00:00:00Z",
            output="out/home.png",
            timeout_s=5,
        )

    def test_it_is_a_runnable_factory(self) -> None:
        assert isinstance(CaptureFactory(StandInCapture, []), RunnableFactory)

    def test_create_builds_the_driver_with_the_requests_and_the_settings(self) -> None:
        requests = [self._request()]
        settings = CaptureSettings(executable="/opt/chromium", limit=3)
        capture = CaptureFactory(StandInCapture, requests, settings).create()
        assert isinstance(capture, StandInCapture)
        assert capture.requests == requests
        assert capture.given_settings == settings
        assert capture.limit == 3

    def test_create_hands_the_privacy_scan_as_the_screen(self) -> None:
        capture = CaptureFactory(StandInCapture, []).create()
        assert isinstance(capture, StandInCapture)
        assert isinstance(capture.given_screen, PrivacyScan)
        assert capture.given_logger is None

    def test_create_does_not_initialise_the_capture(self) -> None:
        capture = CaptureFactory(StandInCapture, [self._request()]).create()
        assert isinstance(capture, StandInCapture)
        assert capture.initialized is False
        assert capture.outcomes == []

    def test_create_returns_a_new_capture_each_time(self) -> None:
        factory = CaptureFactory(StandInCapture, [])
        assert factory.create() is not factory.create()
