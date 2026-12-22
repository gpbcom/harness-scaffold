from __future__ import annotations

from hscaffold.module.spec.capture.browser.browser import BrowserCapture
from hscaffold.module.spec.capture.browser.factory.factory import BrowserCaptureFactory


class TestBrowserCaptureFactory:
    def test_create_returns_a_new_capture_each_time(self) -> None:
        factory = BrowserCaptureFactory([])
        first = factory.create()
        second = factory.create()
        assert isinstance(first, BrowserCapture)
        assert first is not second

    def test_the_capture_gets_the_requests_the_executable_and_the_limit(self) -> None:
        capture = BrowserCaptureFactory([], executable="/opt/chromium", limit=3).create()
        assert capture.requests == []
        assert capture.executable == "/opt/chromium"
        assert capture.limit == 3

    def test_the_capture_has_no_outcome_before_it_runs(self) -> None:
        assert BrowserCaptureFactory([]).create().outcomes == []
