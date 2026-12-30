from __future__ import annotations

import ast
import asyncio
import logging
import socket
from pathlib import Path
from typing import Iterator, List

import pytest

import hscaffold
from hscaffold.module.adoption.screen.link.link import ScreenLinks
from tests.module.adoption.screen.link.stand_in_site import StandInSite

TIMEOUT_S = 5
SCREEN_FOLDER = Path(hscaffold.__file__).resolve().parent / "module" / "adoption" / "screen"


@pytest.fixture
def site() -> Iterator[StandInSite]:
    server = StandInSite()
    server.listen()
    yield server
    server.close()


def anchors(*hrefs: str) -> str:
    links = "".join(f'<a href="{href}">link</a>' for href in hrefs)
    return f"<html><body><a name='no-href'>x</a>{links}</body></html>"


def links_of(site: StandInSite, route: str) -> List[str]:
    return asyncio.run(ScreenLinks(site.url, TIMEOUT_S).links_of(route))


def imported_modules(source: str) -> List[str]:
    names: List[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            names.extend(f"{node.module}.{alias.name}" for alias in node.names)
    return names


class TestScreenLinks:
    def test_the_links_of_a_page_are_sorted_unique_paths_without_query_and_fragment(self, site: StandInSite) -> None:
        site.pages["/"] = anchors("/zeta", "/alpha?page=2", "/alpha#top", "/alpha", f"{site.url}/middle?x=1#y")
        assert links_of(site, "/") == ["/alpha", "/middle", "/zeta"]

    def test_relative_links_are_resolved_against_the_page(self, site: StandInSite) -> None:
        site.pages["/shop/list"] = anchors("item", "./other", "../about", "deep/page")
        assert links_of(site, "/shop/list") == ["/about", "/shop/deep/page", "/shop/item", "/shop/other"]

    def test_a_link_to_another_scheme_host_or_port_is_left_out(self, site: StandInSite) -> None:
        site.pages["/"] = anchors(
            f"http://localhost:{site.port}/other-host",
            f"http://127.0.0.1:{site.port + 1}/other-port",
            f"https://127.0.0.1:{site.port}/other-scheme",
            "//example.invalid/elsewhere",
            "mailto:someone@example.invalid",
            "/kept",
        )
        assert links_of(site, "/") == ["/kept"]

    @pytest.mark.parametrize("route", ["/missing", StandInSite.DATA_PATH])
    def test_an_error_page_or_a_body_that_is_not_html_gives_no_link_and_a_warning(
        self, site: StandInSite, route: str, caplog: pytest.LogCaptureFixture
    ) -> None:
        with caplog.at_level(logging.WARNING):
            assert links_of(site, route) == []
        assert len(site.headers) == 1
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_redirect_on_the_origin_is_followed_and_links_are_resolved_against_its_target(
        self, site: StandInSite
    ) -> None:
        site.redirects["/old"] = "/new/page#top"
        site.pages["/new/page"] = anchors("item")
        assert links_of(site, "/old") == ["/new/item"]
        assert len(site.headers) == 2

    def test_a_redirect_to_another_origin_is_not_followed(
        self, site: StandInSite, caplog: pytest.LogCaptureFixture
    ) -> None:
        other = StandInSite()
        other.listen()
        try:
            other.pages["/"] = anchors("/stolen")
            site.redirects["/away"] = f"{other.url}/"
            with caplog.at_level(logging.WARNING):
                assert links_of(site, "/away") == []
        finally:
            other.close()
        assert other.headers == []
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_endless_redirects_stop_after_the_most_allowed_with_a_warning(
        self, site: StandInSite, caplog: pytest.LogCaptureFixture
    ) -> None:
        site.redirects["/loop"] = "/loop"
        with caplog.at_level(logging.WARNING):
            assert links_of(site, "/loop") == []
        assert len(site.headers) == ScreenLinks.REDIRECT_MAX + 1
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_a_page_that_answers_slowly_lets_another_coroutine_run(self, site: StandInSite) -> None:
        site.pages["/slow"] = anchors("/next")
        site.delays_s["/slow"] = 1.0
        finished: List[str] = []

        async def follow() -> List[str]:
            found = await ScreenLinks(site.url, TIMEOUT_S).links_of("/slow")
            finished.append("links")
            return found

        async def tick() -> None:
            for _ in range(5):
                await asyncio.sleep(0.01)
            finished.append("ticker")

        async def both() -> List[str]:
            found, _ = await asyncio.gather(follow(), tick())
            return found

        assert asyncio.run(both()) == ["/next"]
        assert finished == ["ticker", "links"]

    def test_a_refused_connection_gives_no_link_and_a_warning_without_the_address(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        with socket.socket() as free:
            free.bind(("127.0.0.1", 0))
            port = free.getsockname()[1]
        links = ScreenLinks(f"http://127.0.0.1:{port}", TIMEOUT_S)
        with caplog.at_level(logging.WARNING):
            assert asyncio.run(links.links_of("/?token=hidden-value")) == []
        messages = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
        assert messages
        assert not any("127.0.0.1" in message or "hidden-value" in message for message in messages)

    def test_a_page_that_does_not_answer_in_time_gives_no_link_and_a_warning_without_the_address(
        self, site: StandInSite, caplog: pytest.LogCaptureFixture
    ) -> None:
        site.pages["/silent"] = anchors("/next")
        site.delays_s["/silent"] = 30.0
        with caplog.at_level(logging.WARNING):
            assert asyncio.run(ScreenLinks(site.url, 1).links_of("/silent?token=hidden-value")) == []
        messages = [record.getMessage() for record in caplog.records if record.levelno == logging.WARNING]
        assert messages
        assert not any("127.0.0.1" in message or "hidden-value" in message for message in messages)

    def test_no_request_carries_an_authorization_header(self, site: StandInSite) -> None:
        site.pages["/"] = anchors("/next")
        links_of(site, "/")
        assert site.headers
        assert all("authorization" not in headers for headers in site.headers)

    def test_a_user_written_in_the_address_of_the_application_sends_no_authorization(self, site: StandInSite) -> None:
        site.pages["/"] = anchors("/next")
        links = ScreenLinks(f"http://someone:pass-word@127.0.0.1:{site.port}", TIMEOUT_S)
        assert asyncio.run(links.links_of("/")) == ["/next"]
        assert len(site.headers) == 1
        assert "authorization" not in site.headers[0]

    def test_the_follower_imports_no_http_client(self) -> None:
        source = (SCREEN_FOLDER / "link" / "link.py").read_text(encoding="utf-8")
        assert not [name for name in imported_modules(source) if name.startswith("http.client")]

    def test_the_screen_step_hands_nothing_to_a_thread(self) -> None:
        source = (SCREEN_FOLDER / "step" / "step.py").read_text(encoding="utf-8")
        assert "asyncio.to_thread" not in source
