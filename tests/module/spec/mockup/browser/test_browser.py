from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

import pytest

from hscaffold.model.module.spec.mockup.render.render import MockupRender
from hscaffold.module.spec.mockup.browser.browser import MockupBrowser
from hscaffold.module.spec.mockup.exception import SESpecMockupBrowserMissing


class TestMockupBrowser:
    def _page(self, folder: Path, name: str, body: str) -> Path:
        path = folder / name
        path.write_text(f"<!doctype html><html><body>{body}</body></html>", encoding="utf-8")
        return path

    def _render(self, paths: List[Path]) -> List[MockupRender]:
        browser = MockupBrowser(paths)
        asyncio.run(browser.execute())
        return browser.renders

    def test_a_clean_local_file_gives_one_clean_render(self, chromium: None, tmp_path: Path) -> None:
        page = self._page(tmp_path, "clean.html", "<p>Hello</p>")
        renders = self._render([page])
        assert len(renders) == 1
        assert isinstance(renders[0], MockupRender)
        assert renders[0].path == str(page)
        assert renders[0].is_clean is True

    def test_a_script_calling_console_error_gives_console_errors(self, chromium: None, tmp_path: Path) -> None:
        page = self._page(tmp_path, "error.html", "<script>console.error('boom');</script>")
        render = self._render([page])[0]
        assert any("boom" in message for message in render.console_errors)
        assert render.is_clean is False

    def test_a_script_that_throws_gives_console_errors(self, chromium: None, tmp_path: Path) -> None:
        page = self._page(tmp_path, "throw.html", "<script>throw new Error('crash');</script>")
        render = self._render([page])[0]
        assert any("crash" in message for message in render.console_errors)

    def test_a_remote_script_is_blocked_and_the_render_goes_on(self, chromium: None, tmp_path: Path) -> None:
        page = self._page(
            tmp_path,
            "remote.html",
            '<script src="https://example.com/x.js"></script><img src="https://example.com/y.png"><p>after</p>',
        )
        render = self._render([page])[0]
        assert "https://example.com/x.js" in render.blocked_requests
        assert "https://example.com/y.png" in render.blocked_requests
        assert render.failed_requests == []

    def test_a_missing_local_asset_gives_failed_requests(self, chromium: None, tmp_path: Path) -> None:
        page = self._page(tmp_path, "asset.html", '<img src="absent.png">')
        render = self._render([page])[0]
        assert any("absent.png" in url for url in render.failed_requests)
        assert render.blocked_requests == []

    def test_several_paths_give_one_render_each_in_order(self, chromium: None, tmp_path: Path) -> None:
        pages = [self._page(tmp_path, f"page{index}.html", f"<p>{index}</p>") for index in range(3)]
        renders = self._render(pages)
        assert [render.path for render in renders] == [str(page) for page in pages]

    def test_a_missing_executable_is_refused_without_chromium(self, tmp_path: Path) -> None:
        browser = MockupBrowser([], executable=str(tmp_path / "no-such-chromium"))
        with pytest.raises(SESpecMockupBrowserMissing) as caught:
            asyncio.run(browser.initialize())
        assert SESpecMockupBrowserMissing.EXIT_CODE == caught.value.EXIT_CODE
        assert MockupBrowser.MISSING_CAUSE in str(caught.value)
        assert MockupBrowser.MISSING_ACTION in str(caught.value)

    def test_close_is_safe_after_a_missing_executable(self, tmp_path: Path) -> None:
        browser = MockupBrowser([], executable=str(tmp_path / "no-such-chromium"))
        with pytest.raises(SESpecMockupBrowserMissing):
            asyncio.run(browser.initialize())
        asyncio.run(browser.close())
        asyncio.run(browser.close())

    def test_a_new_browser_has_no_render(self, tmp_path: Path) -> None:
        assert MockupBrowser([tmp_path / "a.html"]).renders == []
