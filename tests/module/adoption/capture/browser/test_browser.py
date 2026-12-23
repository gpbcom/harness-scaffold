from __future__ import annotations

import asyncio
import logging
import socket
import struct
import sys
import zlib
from pathlib import Path
from typing import Callable, Dict, List, Tuple, Union

import psutil
import pytest

from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.model.module.spec.mockup.privacy.enums import PrivacyKind
from hscaffold.model.module.spec.mockup.privacy.finding.finding import PrivacyFinding
from hscaffold.module.adoption.capture.browser.browser import ApplicationBrowserCapture
from hscaffold.module.spec.capture.browser.browser import BrowserCapture
from hscaffold.module.spec.capture.exception import (
    SECaptureError,
    SECaptureRefusedError,
    SECaptureStateNotReachedError,
    SECaptureTargetUnreachableError,
    SECaptureUnavailableError,
    SECaptureUnsupportedInterfaceError,
)
from tests.module.adoption.capture.browser.stand_in_site import StandInSite

Serve = Callable[[Dict[str, Tuple[int, str]]], StandInSite]


class TestApplicationBrowserCapture:
    def _page(self, body: str, head: str = "") -> Tuple[int, str]:
        return 200, (
            "<!doctype html><html><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width, initial-scale=1'>"
            f"{head}</head><body>{body}</body></html>"
        )

    def _make_request(
        self,
        tmp_path: Path,
        target: str,
        output: str = "shot.png",
        width_px: int = 800,
        height_px: int = 600,
        scale_factor: float = 1.0,
        mobile: bool = False,
        theme: str = "light",
        engine: str = "browser",
        kind: InterfaceKind = InterfaceKind.WEB,
        origin: CaptureOrigin = CaptureOrigin.APPLICATION,
    ) -> CaptureRequest:
        device = DeviceConfig.model_validate(
            {
                "name": "mobile" if mobile else "desktop",
                "width-px": width_px,
                "height-px": height_px,
                "scale-factor": scale_factor,
                "mobile": mobile,
            }
        )
        return CaptureRequest(
            interface="backoffice",
            kind=kind,
            engine=InterfaceEngine(engine),
            origin=origin,
            target=target,
            screen="s-f1-01-board",
            state="normal",
            device=device,
            theme=theme,
            locale="en-US",
            timezone="UTC",
            clock="2026-01-01T00:00:00Z",
            output=str(tmp_path / output),
            timeout_s=20,
        )

    def _outcome(self, request: CaptureRequest, base_url: str) -> Union[CaptureResult, SECaptureError]:
        capture = ApplicationBrowserCapture([request], base_url)
        asyncio.run(capture.execute())
        return capture.outcomes[0]

    def _capture(self, request: CaptureRequest, base_url: str) -> CaptureResult:
        outcome = self._outcome(request, base_url)
        if not isinstance(outcome, CaptureResult):
            raise outcome
        return outcome

    def _size(self, path: Path) -> Tuple[int, int]:
        data = path.read_bytes()
        assert data[:8] == b"\x89PNG\r\n\x1a\n"
        width, height = struct.unpack(">II", data[16:24])
        return width, height

    def _first_pixel(self, path: Path) -> Tuple[int, ...]:
        data = path.read_bytes()
        depth, color_type = data[24], data[25]
        assert depth == 8
        channels = {2: 3, 6: 4}[color_type]
        position, idat = 8, b""
        while position < len(data):
            length, kind = struct.unpack(">I4s", data[position : position + 8])
            if kind == b"IDAT":
                idat += data[position + 8 : position + 8 + length]
            position += 12 + length
        row = zlib.decompress(idat)
        return tuple(row[1 : 1 + channels])

    def _browser_processes(self) -> List[psutil.Process]:
        found: List[psutil.Process] = []
        for process in psutil.Process().children(recursive=True):
            try:
                name = process.name().lower()
                if ("chrom" in name or "headless" in name) and process.status() != psutil.STATUS_ZOMBIE:
                    found.append(process)
            except psutil.NoSuchProcess:
                continue
        return found

    def test_capabilities_list_only_the_application_origin(self) -> None:
        capabilities = ApplicationBrowserCapture([], "http://127.0.0.1:1").capabilities()
        assert isinstance(capabilities, CaptureCapabilities)
        assert (capabilities.version_major, capabilities.version_minor) == (1, 0)
        assert set(capabilities.kinds) == {InterfaceKind.DESKTOP, InterfaceKind.MOBILE, InterfaceKind.WEB}
        assert {engine.value for engine in capabilities.engines} == {"browser", "electron", "tauri"}
        assert capabilities.origins == [CaptureOrigin.APPLICATION]
        assert capabilities.features == []

    def test_it_is_a_browser_capture_with_no_refusal_and_no_outcome_at_first(self) -> None:
        capture = ApplicationBrowserCapture([], "http://127.0.0.1:1")
        assert isinstance(capture, BrowserCapture)
        assert capture.base_url == "http://127.0.0.1:1"
        assert capture.refusals == {}
        assert capture.outcomes == []

    @pytest.mark.parametrize(
        ("origin", "engine", "kind"),
        [
            (CaptureOrigin.MOCK_UP, "browser", InterfaceKind.WEB),
            (CaptureOrigin.APPLICATION, "native", InterfaceKind.DESKTOP),
        ],
    )
    def test_a_mock_up_or_a_native_request_is_refused_as_unsupported(
        self, origin: CaptureOrigin, engine: str, kind: InterfaceKind, tmp_path: Path
    ) -> None:
        request = self._make_request(tmp_path, "http://127.0.0.1:1/", origin=origin, engine=engine, kind=kind)
        capture = ApplicationBrowserCapture([request], "http://127.0.0.1:1")
        with pytest.raises(SECaptureUnsupportedInterfaceError):
            asyncio.run(capture.capture(request))
        assert not Path(request.output).exists()

    @pytest.mark.parametrize("scale_factor", [1.0, 2.0])
    def test_a_page_is_captured_at_the_device_size_times_its_scale_factor(
        self, chromium: None, serve: Serve, scale_factor: float, tmp_path: Path
    ) -> None:
        site = serve({"/board": self._page("<h1>Board</h1><p>Contact alex@example.test</p>")})
        request = self._make_request(tmp_path, f"{site.url}/board", scale_factor=scale_factor)
        result = self._capture(request, site.url)
        expected = (int(800 * scale_factor), int(600 * scale_factor))
        assert self._size(Path(request.output)) == expected
        assert (result.width_px, result.height_px) == expected
        assert result.output == request.output
        assert result.browser.startswith("chromium ")
        assert result.digest.startswith("sha256:")
        assert result.blocked_requests == []
        assert "/board" in site.paths

    def test_the_same_page_captured_twice_gives_identical_files_and_digests(
        self, chromium: None, serve: Serve, tmp_path: Path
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
        first = self._make_request(tmp_path, f"{site.url}/moving", output="first.png")
        second = self._make_request(tmp_path, f"{site.url}/moving", output="second.png")
        first_result = self._capture(first, site.url)
        second_result = self._capture(second, site.url)
        assert Path(first.output).read_bytes() == Path(second.output).read_bytes()
        assert first_result.digest == second_result.digest

    def test_the_light_and_the_dark_themes_of_a_page_differ(self, chromium: None, serve: Serve, tmp_path: Path) -> None:
        head = (
            "<style>html,body{margin:0;height:100%;background:#ffffff}"
            "@media (prefers-color-scheme: dark){html,body{background:#000000}}</style>"
        )
        site = serve({"/themed": self._page("<p>Themed</p>", head)})
        light = self._make_request(tmp_path, f"{site.url}/themed", output="light.png", theme="light")
        dark = self._make_request(tmp_path, f"{site.url}/themed", output="dark.png", theme="dark")
        assert self._capture(light, site.url).digest != self._capture(dark, site.url).digest
        assert sum(self._first_pixel(Path(light.output))[:3]) > 600
        assert sum(self._first_pixel(Path(dark.output))[:3]) < 100

    def test_a_mobile_device_is_emulated_with_its_user_agent_and_touch(
        self, chromium: None, serve: Serve, tmp_path: Path
    ) -> None:
        head = "<style>html,body{margin:0;height:100%;background:#ffffff}</style>"
        body = (
            "<script>if(/iPhone/.test(navigator.userAgent)&&matchMedia('(pointer: coarse)').matches)"
            "{document.documentElement.style.background='#000000';document.body.style.background='#000000';}</script>"
        )
        site = serve({"/device": self._page(body, head)})
        desktop = self._make_request(tmp_path, f"{site.url}/device", output="desktop.png")
        mobile = self._make_request(
            tmp_path,
            f"{site.url}/device",
            output="mobile.png",
            width_px=390,
            height_px=844,
            mobile=True,
            kind=InterfaceKind.MOBILE,
        )
        self._capture(desktop, site.url)
        self._capture(mobile, site.url)
        assert self._size(Path(mobile.output)) == (390, 844)
        assert sum(self._first_pixel(Path(desktop.output))[:3]) > 600
        assert sum(self._first_pixel(Path(mobile.output))[:3]) < 100

    def test_a_request_to_another_host_is_blocked_and_listed(
        self, chromium: None, serve: Serve, tmp_path: Path
    ) -> None:
        other = serve({"/x.png": (200, "other")})
        foreign = f"http://localhost:{other.port}/x.png"
        site = serve({"/remote": self._page(f"<img src='{foreign}'><img src='/own.png'><p>after</p>")})
        request = self._make_request(tmp_path, f"{site.url}/remote")
        result = self._capture(request, site.url)
        assert result.blocked_requests == [foreign]
        assert other.paths == []
        assert "/own.png" in site.paths
        assert Path(request.output).is_file()

    @pytest.mark.parametrize("status", [404, 500])
    def test_an_error_status_means_the_state_is_not_reached(
        self, chromium: None, serve: Serve, status: int, tmp_path: Path
    ) -> None:
        site = serve({"/broken": (status, "<p>Broken</p>")})
        address = f"{site.url}/broken"
        request = self._make_request(tmp_path, address)
        outcome = self._outcome(request, site.url)
        assert isinstance(outcome, SECaptureStateNotReachedError)
        assert address in outcome.cause
        assert str(status) in outcome.cause.replace(address, "")
        assert not Path(request.output).exists()

    def test_a_port_that_does_not_answer_means_the_target_is_unreachable(self, chromium: None, tmp_path: Path) -> None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as silent:
            silent.bind(("127.0.0.1", 0))
            base_url = f"http://127.0.0.1:{silent.getsockname()[1]}"
            request = self._make_request(tmp_path, f"{base_url}/board")
            outcome = self._outcome(request, base_url)
        assert isinstance(outcome, SECaptureTargetUnreachableError)
        assert not Path(request.output).exists()

    def test_a_page_with_real_looking_personal_data_is_refused_and_no_file_is_written(
        self, chromium: None, serve: Serve, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        site = serve({"/leaking": self._page("<p>Contact jane.doe@acme-corp.com</p>")})
        address = f"{site.url}/leaking"
        request = self._make_request(tmp_path, address)
        capture = ApplicationBrowserCapture([request], site.url)
        with caplog.at_level(logging.DEBUG):
            asyncio.run(capture.execute())
        outcome = capture.outcomes[0]
        assert isinstance(outcome, SECaptureRefusedError)
        assert address in outcome.cause
        assert str(PrivacyKind.EMAIL) in outcome.cause
        assert "jane.doe@acme-corp.com" in outcome.cause
        assert outcome.action == ApplicationBrowserCapture.REFUSED_ACTION
        assert not Path(request.output).exists()
        assert capture.refusals == {
            request.output: [PrivacyFinding(kind=PrivacyKind.EMAIL, text="jane.doe@acme-corp.com")]
        }
        assert "jane.doe" not in caplog.text

    def test_a_capture_before_initialize_raises_unavailable(self, tmp_path: Path) -> None:
        request = self._make_request(tmp_path, "http://127.0.0.1:1/")
        with pytest.raises(SECaptureUnavailableError):
            asyncio.run(ApplicationBrowserCapture([request], "http://127.0.0.1:1").capture(request))

    @pytest.mark.parametrize("executable", ["no-such-chromium", sys.executable])
    def test_close_is_safe_after_a_failed_or_partial_initialize_and_twice(
        self, executable: str, tmp_path: Path
    ) -> None:
        path = executable if executable == sys.executable else str(tmp_path / executable)
        capture = ApplicationBrowserCapture([], "http://127.0.0.1:1", executable=path)

        async def scenario() -> None:
            with pytest.raises(SECaptureUnavailableError):
                await capture.initialize()
            await capture.close()
            await capture.close()

        asyncio.run(scenario())
        assert capture.browser is None
        assert capture.playwright is None
        assert self._browser_processes() == []

    def test_no_chromium_process_remains_after_close(self, chromium: None) -> None:
        capture = ApplicationBrowserCapture([], "http://127.0.0.1:1")

        async def scenario() -> List[psutil.Process]:
            await capture.initialize()
            try:
                launched = self._browser_processes()
            finally:
                await capture.close()
                await capture.close()
            return launched

        launched = asyncio.run(scenario())
        assert launched != []
        _, alive = psutil.wait_procs(launched, timeout=10)
        assert [process for process in alive if process.status() != psutil.STATUS_ZOMBIE] == []
        assert self._browser_processes() == []
