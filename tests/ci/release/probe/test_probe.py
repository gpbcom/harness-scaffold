from __future__ import annotations

# Standard library imports
from socket import AF_INET, SOCK_STREAM, socket

# Third-party imports
import pytest

# First-party imports
from tests.ci.release.probe.probe import UrlProbe
from tests.ci.release.probe.server import StandInServer


class TestUrlProbe:
    def test_an_address_answering_200_answers_on_the_first_request(self) -> None:
        with StandInServer() as server:
            assert UrlProbe(wait_s=0.0).answers(server.url("/ok")) is True
        assert server.requests == {"/ok": 1}

    def test_a_redirect_is_followed_and_answers(self) -> None:
        with StandInServer() as server:
            assert UrlProbe(wait_s=0.0).answers(server.url("/moved")) is True
        assert server.requests == {"/moved": 1, "/ok": 1}

    @pytest.mark.parametrize("path", ["/missing", "/broken"])
    def test_an_error_status_does_not_answer_after_exactly_three_requests(self, path: str) -> None:
        with StandInServer() as server:
            assert UrlProbe(wait_s=0.0).answers(server.url(path)) is False
        assert server.requests == {path: 3}

    def test_a_flaky_address_answers_on_its_third_request(self) -> None:
        with StandInServer() as server:
            assert UrlProbe(wait_s=0.0).answers(server.url("/flaky")) is True
        assert server.requests == {"/flaky": 3}

    def test_a_port_nobody_listens_on_does_not_answer_and_raises_nothing(self) -> None:
        # A socket that is bound but never listens holds its port, and every connection to it is refused.
        with socket(AF_INET, SOCK_STREAM) as unused:
            unused.bind(("127.0.0.1", 0))
            url = f"http://127.0.0.1:{unused.getsockname()[1]}/ok"
            assert UrlProbe(wait_s=0.0).answers(url) is False

    def test_silent_lists_each_silent_address_once_in_first_seen_order_and_probes_each_once(self) -> None:
        with StandInServer() as server:
            missing, ok, broken = server.url("/missing"), server.url("/ok"), server.url("/broken")
            silent = UrlProbe(wait_s=0.0).silent([missing, ok, broken, missing, ok, broken])
        assert silent == [missing, broken]
        assert server.requests == {"/missing": 3, "/ok": 1, "/broken": 3}

    @pytest.mark.parametrize(
        ("tries", "wait_s", "timeout_s"),
        [
            (0, 0.0, 10.0),
            (-1, 0.0, 10.0),
            (3, -0.1, 10.0),
            (3, 0.0, 0.0),
            (3, 0.0, -1.0),
        ],
    )
    def test_a_probe_with_a_value_out_of_bounds_is_refused(self, tries: int, wait_s: float, timeout_s: float) -> None:
        with pytest.raises(ValueError):  # noqa: PT011
            UrlProbe(tries=tries, wait_s=wait_s, timeout_s=timeout_s)
