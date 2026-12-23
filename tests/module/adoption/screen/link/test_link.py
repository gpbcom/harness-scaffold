from __future__ import annotations

import logging
import socket
from typing import Iterator, List

import pytest

from hscaffold.module.adoption.screen.link.link import ScreenLinks
from tests.module.adoption.screen.link.stand_in_site import StandInSite

TIMEOUT_S = 5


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
    return ScreenLinks(site.url, TIMEOUT_S).links_of(route)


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

    def test_a_refused_connection_gives_no_link_and_a_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        with socket.socket() as free:
            free.bind(("127.0.0.1", 0))
            port = free.getsockname()[1]
        with caplog.at_level(logging.WARNING):
            assert ScreenLinks(f"http://127.0.0.1:{port}", TIMEOUT_S).links_of("/") == []
        assert any(record.levelno == logging.WARNING for record in caplog.records)

    def test_no_request_carries_an_authorization_header(self, site: StandInSite) -> None:
        site.pages["/"] = anchors("/next")
        links_of(site, "/")
        assert site.headers
        assert all("authorization" not in headers for headers in site.headers)
