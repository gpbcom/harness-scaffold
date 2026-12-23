from __future__ import annotations

from pathlib import Path

from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.module.adoption.capture.browser.browser import ApplicationBrowserCapture
from hscaffold.module.adoption.capture.browser.factory.factory import ApplicationBrowserCaptureFactory


class TestApplicationBrowserCaptureFactory:
    def _make_request(self, tmp_path: Path) -> CaptureRequest:
        return CaptureRequest(
            interface="backoffice",
            kind=InterfaceKind.WEB,
            engine=InterfaceEngine("browser"),
            origin=CaptureOrigin.APPLICATION,
            target="http://127.0.0.1:8000/board",
            screen="s-f1-01-board",
            state="normal",
            device=DeviceConfig.model_validate({"name": "desktop"}),
            theme="light",
            locale="en-US",
            timezone="UTC",
            clock="2026-01-01T00:00:00Z",
            output=str(tmp_path / "shot.png"),
            timeout_s=20,
        )

    def test_create_returns_a_new_capture_each_time(self) -> None:
        factory = ApplicationBrowserCaptureFactory([], "http://127.0.0.1:8000")
        first = factory.create()
        second = factory.create()
        assert isinstance(first, ApplicationBrowserCapture)
        assert first is not second

    def test_the_capture_gets_the_requests_the_base_url_the_executable_and_the_limit(self, tmp_path: Path) -> None:
        request = self._make_request(tmp_path)
        capture = ApplicationBrowserCaptureFactory(
            [request], "http://127.0.0.1:8000", executable="/opt/chromium", limit=3
        ).create()
        assert capture.requests == [request]
        assert capture.base_url == "http://127.0.0.1:8000"
        assert capture.executable == "/opt/chromium"
        assert capture.limit == 3

    def test_the_capture_is_not_initialised(self) -> None:
        capture = ApplicationBrowserCaptureFactory([], "http://127.0.0.1:8000").create()
        assert capture.browser is None
        assert capture.playwright is None
        assert capture.outcomes == []
        assert capture.refusals == {}
