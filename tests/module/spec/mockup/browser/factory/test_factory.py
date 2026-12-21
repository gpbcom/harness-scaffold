from __future__ import annotations

from pathlib import Path

from hscaffold.module.spec.mockup.browser.browser import MockupBrowser
from hscaffold.module.spec.mockup.browser.factory.factory import MockupBrowserFactory


class TestMockupBrowserFactory:
    def test_create_returns_a_new_browser_each_time(self, tmp_path: Path) -> None:
        factory = MockupBrowserFactory([tmp_path / "a.html"])
        first = factory.create()
        second = factory.create()
        assert isinstance(first, MockupBrowser)
        assert first is not second

    def test_the_browser_gets_the_paths_and_the_executable(self, tmp_path: Path) -> None:
        page = tmp_path / "a.html"
        browser = MockupBrowserFactory([page], executable="/opt/chromium").create()
        assert browser.paths == [page]
        assert browser.executable == "/opt/chromium"

    def test_the_browser_is_not_initialised(self, tmp_path: Path) -> None:
        assert MockupBrowserFactory([tmp_path / "a.html"]).create().renders == []
