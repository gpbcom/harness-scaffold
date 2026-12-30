from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, List

import pytest

from hscaffold.extension.adapter.capture.playwright.playwright import BrowserCapture
from hscaffold.model.extension.adapter.capture.exception import SECaptureUnavailableError
from hscaffold.model.module.spec.mockup.render.render import MockupRender

WritePage = Callable[..., Path]


class TestInspect:
    def _inspect(self, paths: List[Path], timeout_s: int = 30) -> List[MockupRender]:
        capture = BrowserCapture([])

        async def scenario() -> List[MockupRender]:
            await capture.initialize()
            try:
                return [await capture.inspect(path, timeout_s) for path in paths]
            finally:
                await capture.close()

        return asyncio.run(scenario())

    def test_a_clean_local_file_gives_one_clean_render(self, chromium: None, write_page: WritePage) -> None:
        page = write_page("clean.html", "<p>Hello</p>")
        render = self._inspect([page])[0]
        assert isinstance(render, MockupRender)
        assert render.path == str(page)
        assert render.is_clean is True

    @pytest.mark.parametrize(
        ("script", "message"),
        [("console.error('boom');", "boom"), ("throw new Error('crash');", "crash")],
    )
    def test_a_script_that_reports_or_throws_an_error_gives_console_errors(
        self, chromium: None, write_page: WritePage, script: str, message: str
    ) -> None:
        page = write_page("error.html", f"<script>{script}</script>")
        render = self._inspect([page])[0]
        assert any(message in error for error in render.console_errors)
        assert render.is_clean is False

    def test_a_remote_script_is_blocked_and_the_render_goes_on(self, chromium: None, write_page: WritePage) -> None:
        page = write_page(
            "remote.html",
            '<script src="https://example.com/x.js"></script><img src="https://example.com/y.png"><p>after</p>',
        )
        render = self._inspect([page])[0]
        assert "https://example.com/x.js" in render.blocked_requests
        assert "https://example.com/y.png" in render.blocked_requests
        assert render.failed_requests == []

    def test_a_missing_local_asset_gives_failed_requests(self, chromium: None, write_page: WritePage) -> None:
        page = write_page("asset.html", '<img src="absent.png">')
        render = self._inspect([page])[0]
        assert any("absent.png" in url for url in render.failed_requests)
        assert render.blocked_requests == []

    def test_several_paths_give_one_render_each_in_order_with_nothing_carried_over(
        self, chromium: None, write_page: WritePage
    ) -> None:
        pages = [
            write_page("page0.html", "<script>console.error('boom');</script>"),
            write_page("page1.html", "<p>1</p>"),
            write_page("page2.html", "<p>2</p>"),
        ]
        renders = self._inspect(pages)
        assert [render.path for render in renders] == [str(page) for page in pages]
        assert [render.is_clean for render in renders] == [False, True, True]

    def test_a_file_that_cannot_be_loaded_is_a_console_error_and_is_not_raised(
        self, chromium: None, tmp_path: Path
    ) -> None:
        render = self._inspect([tmp_path / "absent.html"])[0]
        assert render.console_errors != []

    def test_a_page_that_never_loads_is_a_console_error_and_is_not_raised(
        self, chromium: None, write_page: WritePage
    ) -> None:
        page = write_page("loop.html", "<script>while(true){}</script>")
        render = self._inspect([page], timeout_s=1)[0]
        assert render.console_errors != []

    def test_an_inspection_before_initialize_raises_unavailable(self, write_page: WritePage) -> None:
        page = write_page("clean.html", "<p>Hello</p>")
        with pytest.raises(SECaptureUnavailableError):
            asyncio.run(BrowserCapture([]).inspect(page))
