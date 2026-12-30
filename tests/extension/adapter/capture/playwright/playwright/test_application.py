from __future__ import annotations

import asyncio
import logging
import socket
from pathlib import Path
from typing import Callable, Dict, Optional, Tuple, Union

import pytest

from hscaffold.extension.adapter.capture.playwright.playwright import BrowserCapture
from hscaffold.model.core.config.interface.enums import InterfaceKind
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureError,
    SECaptureRefusedError,
    SECaptureStateNotReachedError,
    SECaptureTargetUnreachableError,
)
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.model.module.spec.mockup.privacy.enums import PrivacyKind
from hscaffold.model.module.spec.mockup.privacy.finding.finding import PrivacyFinding
from hscaffold.module.spec.mockup.privacy.privacy import PrivacyScan
from tests.extension.adapter.capture.playwright.playwright.stand_in_site import StandInSite

Serve = Callable[[Dict[str, Tuple[int, str]]], StandInSite]
MakeRequest = Callable[..., CaptureRequest]
PngSize = Callable[[Path], Tuple[int, int]]
FirstPixel = Callable[[Path], Tuple[int, ...]]


class TestApplicationCapture:
    def _page(self, body: str, head: str = "") -> Tuple[int, str]:
        return 200, (
            "<!doctype html><html><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width, initial-scale=1'>"
            f"{head}</head><body>{body}</body></html>"
        )

    def _outcome(self, request: CaptureRequest, base_url: Optional[str]) -> Union[CaptureResult, SECaptureError]:
        capture = BrowserCapture([request], CaptureSettings(base_url=base_url))
        asyncio.run(capture.execute())
        return capture.outcomes[0]

    def _capture(self, request: CaptureRequest, base_url: Optional[str]) -> CaptureResult:
        outcome = self._outcome(request, base_url)
        if not isinstance(outcome, CaptureResult):
            raise outcome
        return outcome

    @pytest.mark.parametrize("scale_factor", [1.0, 2.0])
    def test_a_page_is_captured_at_the_device_size_times_its_scale_factor(
        self,
        chromium: None,
        serve: Serve,
        scale_factor: float,
        make_request: MakeRequest,
        png_size: PngSize,
    ) -> None:
        site = serve({"/board": self._page("<h1>Board</h1><p>Contact alex@example.test</p>")})
        request = make_request(f"{site.url}/board", origin=CaptureOrigin.APPLICATION, scale_factor=scale_factor)
        result = self._capture(request, site.url)
        expected = (int(800 * scale_factor), int(600 * scale_factor))
        assert png_size(Path(request.output)) == expected
        assert (result.width_px, result.height_px) == expected
        assert result.output == request.output
        assert result.browser.startswith("chromium ")
        assert result.digest.startswith("sha256:")
        assert result.blocked_requests == []
        assert "/board" in site.paths

    def test_the_same_page_captured_twice_gives_identical_files_and_digests(
        self, chromium: None, serve: Serve, make_request: MakeRequest
    ) -> None:
        head = (
            "<style>@keyframes slide{from{margin-left:0}to{margin-left:300px}}"
            "#box{width:50px;height:50px;background:#36c;animation:slide 2s infinite alternate}</style>"
        )
        body = (
            "<div id='box'></div><input id='field' value='x'><p id='now'></p>"
            "<script>document.getElementById('now').textContent=String(Date.now())+' '+String(Math.random());"
            "document.getElementById('field').focus();</script>"
        )
        site = serve({"/moving": self._page(body, head)})
        address = f"{site.url}/moving"
        first = make_request(address, origin=CaptureOrigin.APPLICATION, output="first.png")
        second = make_request(address, origin=CaptureOrigin.APPLICATION, output="second.png")
        first_result = self._capture(first, site.url)
        second_result = self._capture(second, site.url)
        assert Path(first.output).read_bytes() == Path(second.output).read_bytes()
        assert first_result.digest == second_result.digest

    def test_the_light_and_the_dark_themes_of_a_page_differ(
        self, chromium: None, serve: Serve, make_request: MakeRequest, first_pixel: FirstPixel
    ) -> None:
        head = (
            "<style>html,body{margin:0;height:100%;background:#ffffff}"
            "@media (prefers-color-scheme: dark){html,body{background:#000000}}</style>"
        )
        site = serve({"/themed": self._page("<p>Themed</p>", head)})
        address = f"{site.url}/themed"
        light = make_request(address, origin=CaptureOrigin.APPLICATION, output="light.png", theme="light")
        dark = make_request(address, origin=CaptureOrigin.APPLICATION, output="dark.png", theme="dark")
        assert self._capture(light, site.url).digest != self._capture(dark, site.url).digest
        assert sum(first_pixel(Path(light.output))[:3]) > 600
        assert sum(first_pixel(Path(dark.output))[:3]) < 100

    def test_a_mobile_device_is_emulated_with_its_user_agent_and_touch(
        self,
        chromium: None,
        serve: Serve,
        make_request: MakeRequest,
        png_size: PngSize,
        first_pixel: FirstPixel,
    ) -> None:
        head = "<style>html,body{margin:0;height:100%;background:#ffffff}</style>"
        body = (
            "<script>if(/iPhone/.test(navigator.userAgent)&&matchMedia('(pointer: coarse)').matches)"
            "{document.documentElement.style.background='#000000';document.body.style.background='#000000';}</script>"
        )
        site = serve({"/device": self._page(body, head)})
        address = f"{site.url}/device"
        desktop = make_request(address, origin=CaptureOrigin.APPLICATION, output="desktop.png")
        mobile = make_request(
            address,
            origin=CaptureOrigin.APPLICATION,
            output="mobile.png",
            width_px=390,
            height_px=844,
            mobile=True,
            kind=InterfaceKind.MOBILE,
        )
        self._capture(desktop, site.url)
        self._capture(mobile, site.url)
        assert png_size(Path(mobile.output)) == (390, 844)
        assert sum(first_pixel(Path(desktop.output))[:3]) > 600
        assert sum(first_pixel(Path(mobile.output))[:3]) < 100

    @pytest.mark.parametrize("with_base_url", [True, False])
    def test_a_request_to_another_host_is_blocked_and_listed(
        self, chromium: None, serve: Serve, with_base_url: bool, make_request: MakeRequest
    ) -> None:
        other = serve({"/x.png": (200, "other")})
        foreign = f"http://localhost:{other.port}/x.png"
        site = serve({"/remote": self._page(f"<img src='{foreign}'><img src='/own.png'><p>after</p>")})
        request = make_request(f"{site.url}/remote", origin=CaptureOrigin.APPLICATION)
        result = self._capture(request, site.url if with_base_url else None)
        assert result.blocked_requests == [foreign]
        assert other.paths == []
        assert "/own.png" in site.paths
        assert Path(request.output).is_file()

    def test_only_the_origin_of_the_base_url_is_reached_not_that_of_the_target(
        self, chromium: None, serve: Serve, make_request: MakeRequest
    ) -> None:
        application = serve({})
        elsewhere = serve({"/board": self._page("<p>Elsewhere</p>")})
        request = make_request(f"{elsewhere.url}/board", origin=CaptureOrigin.APPLICATION)
        assert isinstance(self._outcome(request, application.url), SECaptureTargetUnreachableError)
        assert elsewhere.paths == []
        assert not Path(request.output).exists()

    @pytest.mark.parametrize("status", [404, 500])
    def test_an_error_status_means_the_state_is_not_reached(
        self, chromium: None, serve: Serve, status: int, make_request: MakeRequest
    ) -> None:
        site = serve({"/broken": (status, "<p>Broken</p>")})
        address = f"{site.url}/broken"
        request = make_request(address, origin=CaptureOrigin.APPLICATION)
        outcome = self._outcome(request, site.url)
        assert isinstance(outcome, SECaptureStateNotReachedError)
        assert address in outcome.cause
        assert str(status) in outcome.cause.replace(address, "")
        assert not Path(request.output).exists()

    def test_a_port_that_does_not_answer_means_the_target_is_unreachable(
        self, chromium: None, make_request: MakeRequest
    ) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as silent:
            silent.bind(("127.0.0.1", 0))
            base_url = f"http://127.0.0.1:{silent.getsockname()[1]}"
            request = make_request(f"{base_url}/board", origin=CaptureOrigin.APPLICATION)
            outcome = self._outcome(request, base_url)
        assert isinstance(outcome, SECaptureTargetUnreachableError)
        assert not Path(request.output).exists()

    def test_a_page_with_real_looking_personal_data_is_refused_and_no_file_is_written(
        self, chromium: None, serve: Serve, make_request: MakeRequest, caplog: pytest.LogCaptureFixture
    ) -> None:
        site = serve({"/leaking": self._page("<p>Contact jane.doe@acme-corp.com</p>")})
        address = f"{site.url}/leaking"
        request = make_request(address, origin=CaptureOrigin.APPLICATION)
        capture = BrowserCapture([request], CaptureSettings(base_url=site.url), PrivacyScan())
        with caplog.at_level(logging.DEBUG):
            asyncio.run(capture.execute())
        outcome = capture.outcomes[0]
        assert isinstance(outcome, SECaptureRefusedError)
        assert address in outcome.cause
        assert str(PrivacyKind.EMAIL) in outcome.cause
        assert "jane.doe@acme-corp.com" in outcome.cause
        assert "test environment" in outcome.action
        assert not Path(request.output).exists()
        assert capture.refusals == {
            request.output: [PrivacyFinding(kind=PrivacyKind.EMAIL, text="jane.doe@acme-corp.com")]
        }
        assert "jane.doe" not in caplog.text
