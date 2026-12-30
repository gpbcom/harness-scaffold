from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.capture.exception import SECaptureUnavailableError
from hscaffold.module.spec.mockup.browser.browser import MockupBrowser
from hscaffold.module.spec.mockup.exception import SESpecMockupBrowserMissing
from tests.module.spec.mockup.browser.stand_in_capture import StandInCapture


class TestMockupBrowser:
    def test_several_paths_give_one_render_each_in_order(self, tmp_path: Path) -> None:
        pages = [tmp_path / f"page{index}.html" for index in range(3)]
        capture = StandInCapture()
        browser = MockupBrowser(pages, capture)

        asyncio.run(browser.execute())

        assert [render.path for render in browser.renders] == [str(page) for page in pages]
        assert capture.inspected == [(page, MockupBrowser.TIMEOUT_S) for page in pages]
        assert capture.closes == 1

    def test_the_renders_are_what_the_capture_reports(self, tmp_path: Path) -> None:
        capture = StandInCapture()
        capture.console_errors = ["boom"]
        browser = MockupBrowser([tmp_path / "a.html"], capture)

        asyncio.run(browser.execute())

        assert [render.console_errors for render in browser.renders] == [["boom"]]
        assert browser.renders[0].is_clean is False

    def test_an_unavailable_capture_is_reported_as_a_missing_browser(self, tmp_path: Path) -> None:
        capture = StandInCapture()
        capture.unavailable = True
        browser = MockupBrowser([tmp_path / "a.html"], capture)

        with pytest.raises(SESpecMockupBrowserMissing) as caught:
            asyncio.run(browser.initialize())

        assert caught.value.EXIT_CODE == ExitCode.USAGE
        assert MockupBrowser.MISSING_CAUSE in str(caught.value)
        assert MockupBrowser.MISSING_ACTION in str(caught.value)
        assert isinstance(caught.value.__cause__, SECaptureUnavailableError)
        assert capture.inspected == []

    def test_close_is_safe_after_a_failed_initialize_and_when_called_twice(self, tmp_path: Path) -> None:
        capture = StandInCapture()
        capture.unavailable = True
        browser = MockupBrowser([tmp_path / "a.html"], capture)
        with pytest.raises(SESpecMockupBrowserMissing):
            asyncio.run(browser.initialize())

        asyncio.run(browser.close())
        asyncio.run(browser.close())

        assert capture.closes == 2

    def test_a_new_browser_has_no_render(self, tmp_path: Path) -> None:
        capture = StandInCapture()
        browser = MockupBrowser([tmp_path / "a.html"], capture)

        assert browser.renders == []
        assert browser.paths == [tmp_path / "a.html"]
        assert browser.capture is capture
