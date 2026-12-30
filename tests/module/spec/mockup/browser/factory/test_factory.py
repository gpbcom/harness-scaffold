from __future__ import annotations

from pathlib import Path
from typing import Optional

import pytest

from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.module.spec.mockup.browser.browser import MockupBrowser
from hscaffold.module.spec.mockup.browser.factory.factory import MockupBrowserFactory
from tests.module.spec.mockup.browser.stand_in_capture import StandInCapture


class TestMockupBrowserFactory:
    def test_create_returns_a_new_browser_and_capture_each_time(self, tmp_path: Path) -> None:
        factory = MockupBrowserFactory([tmp_path / "a.html"], StandInCapture)

        first = factory.create()
        second = factory.create()

        assert isinstance(first, MockupBrowser)
        assert first is not second
        assert first.capture is not second.capture

    @pytest.mark.parametrize("executable", [None, "/opt/chromium"])
    def test_the_browser_gets_the_paths_and_a_capture_of_the_driver(
        self, tmp_path: Path, executable: Optional[str]
    ) -> None:
        page = tmp_path / "a.html"

        browser = MockupBrowserFactory([page], StandInCapture, executable=executable).create()

        assert browser.paths == [page]
        assert isinstance(browser.capture, StandInCapture)
        assert browser.capture.settings == CaptureSettings(executable=executable)
        assert browser.capture.requests == []

    def test_the_browser_is_not_initialised(self, tmp_path: Path) -> None:
        browser = MockupBrowserFactory([tmp_path / "a.html"], StandInCapture).create()

        assert browser.renders == []
