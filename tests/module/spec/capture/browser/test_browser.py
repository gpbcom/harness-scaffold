from __future__ import annotations

import asyncio
import struct
import zlib
from pathlib import Path
from typing import Tuple, Union

import pytest

from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.module.spec.capture.browser.browser import BrowserCapture
from hscaffold.module.spec.capture.exception import (
    SECaptureError,
    SECaptureRefusedError,
    SECaptureTargetUnreachableError,
    SECaptureUnavailableError,
    SECaptureUnsupportedInterfaceError,
)


class TestBrowserCapture:
    def _make_request(
        self,
        tmp_path: Path,
        target: Path,
        output: str = "shot.png",
        width_px: int = 800,
        height_px: int = 600,
        scale_factor: float = 1.0,
        mobile: bool = False,
        theme: str = "light",
        engine: str = "browser",
        kind: InterfaceKind = InterfaceKind.WEB,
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
            origin=CaptureOrigin("mock-up"),
            target=str(target),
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

    def _capture(self, request: CaptureRequest) -> CaptureResult:
        browser = BrowserCapture([request])
        asyncio.run(browser.execute())
        outcome = browser.outcomes[0]
        if not isinstance(outcome, CaptureResult):
            raise outcome
        return outcome

    def _outcome(self, request: CaptureRequest) -> Union[CaptureResult, SECaptureError]:
        browser = BrowserCapture([request])
        asyncio.run(browser.execute())
        return browser.outcomes[0]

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

    def test_capabilities_list_what_the_browser_captures(self) -> None:
        capabilities = BrowserCapture([]).capabilities()
        assert isinstance(capabilities, CaptureCapabilities)
        assert (capabilities.version_major, capabilities.version_minor) == (1, 0)
        assert set(capabilities.kinds) == {InterfaceKind.DESKTOP, InterfaceKind.MOBILE, InterfaceKind.WEB}
        assert {engine.value for engine in capabilities.engines} == {"browser", "electron", "tauri"}
        assert [origin.value for origin in capabilities.origins] == ["mock-up"]
        assert capabilities.features == []

    def test_capabilities_fit_a_web_mock_up_in_a_browser_and_no_native_engine(self) -> None:
        capabilities = BrowserCapture([]).capabilities()
        origin = CaptureOrigin("mock-up")
        assert capabilities.fits(InterfaceKind.WEB, InterfaceEngine("browser"), origin) is True
        assert capabilities.fits(InterfaceKind.DESKTOP, InterfaceEngine("native"), origin) is False

    def test_an_engine_it_does_not_list_is_refused_before_anything_is_opened(
        self, plain_page: Path, tmp_path: Path
    ) -> None:
        request = self._make_request(tmp_path, plain_page, engine="native", kind=InterfaceKind.DESKTOP)
        browser = BrowserCapture([request])
        with pytest.raises(SECaptureUnsupportedInterfaceError):
            asyncio.run(browser.capture(request))
        assert not Path(request.output).exists()

    def test_the_png_of_a_desktop_device_is_the_size_of_its_viewport(
        self, chromium: None, plain_page: Path, tmp_path: Path
    ) -> None:
        request = self._make_request(tmp_path, plain_page)
        result = self._capture(request)
        assert self._size(Path(request.output)) == (800, 600)
        assert (result.width_px, result.height_px) == (800, 600)
        assert result.output == request.output

    def test_a_mobile_device_gives_the_width_of_its_viewport(
        self, chromium: None, plain_page: Path, tmp_path: Path
    ) -> None:
        request = self._make_request(
            tmp_path, plain_page, width_px=390, height_px=844, mobile=True, kind=InterfaceKind.MOBILE
        )
        self._capture(request)
        assert self._size(Path(request.output))[0] == 390

    def test_a_scale_factor_of_two_doubles_the_size(self, chromium: None, plain_page: Path, tmp_path: Path) -> None:
        request = self._make_request(tmp_path, plain_page, scale_factor=2.0)
        result = self._capture(request)
        assert self._size(Path(request.output)) == (1600, 1200)
        assert (result.width_px, result.height_px) == (1600, 1200)

    def test_the_result_names_the_browser_the_system_and_the_digest(
        self, chromium: None, plain_page: Path, tmp_path: Path
    ) -> None:
        result = self._capture(self._make_request(tmp_path, plain_page))
        assert result.browser.startswith("chromium ")
        assert result.system == result.system.lower() != ""
        assert result.digest.startswith("sha256:")
        assert len(result.digest) == len("sha256:") + 64
        assert result.blocked_requests == []

    def test_the_same_request_twice_gives_identical_files_and_digests(
        self, chromium: None, moving_page: Path, tmp_path: Path
    ) -> None:
        first = self._make_request(tmp_path, moving_page, output="first.png")
        second = self._make_request(tmp_path, moving_page, output="second.png")
        first_result = self._capture(first)
        second_result = self._capture(second)
        assert Path(first.output).read_bytes() == Path(second.output).read_bytes()
        assert first_result.digest == second_result.digest

    def test_the_light_and_the_dark_themes_differ_and_the_dark_one_is_dark(
        self, chromium: None, themed_page: Path, tmp_path: Path
    ) -> None:
        light = self._make_request(tmp_path, themed_page, output="light.png", theme="light")
        dark = self._make_request(tmp_path, themed_page, output="dark.png", theme="dark")
        light_result = self._capture(light)
        dark_result = self._capture(dark)
        assert light_result.digest != dark_result.digest
        assert sum(self._first_pixel(Path(light.output))[:3]) > 600
        assert sum(self._first_pixel(Path(dark.output))[:3]) < 100

    def test_a_remote_resource_is_blocked_and_listed_and_the_page_is_captured(
        self, chromium: None, remote_page: Path, tmp_path: Path
    ) -> None:
        request = self._make_request(tmp_path, remote_page)
        result = self._capture(request)
        assert "https://example.com/x.png" in result.blocked_requests
        assert Path(request.output).is_file()

    def test_a_missing_target_raises_target_unreachable(self, chromium: None, tmp_path: Path) -> None:
        request = self._make_request(tmp_path, tmp_path / "absent.html")
        assert isinstance(self._outcome(request), SECaptureTargetUnreachableError)
        assert not Path(request.output).exists()

    def test_a_page_with_a_real_looking_email_is_refused_and_no_file_is_written(
        self, chromium: None, leaking_page: Path, tmp_path: Path
    ) -> None:
        request = self._make_request(tmp_path, leaking_page)
        assert isinstance(self._outcome(request), SECaptureRefusedError)
        assert not Path(request.output).exists()

    def test_a_missing_executable_makes_initialize_raise_unavailable(self, tmp_path: Path) -> None:
        browser = BrowserCapture([], executable=str(tmp_path / "no-such-chromium"))
        with pytest.raises(SECaptureUnavailableError) as caught:
            asyncio.run(browser.initialize())
        assert caught.value.exit_code == caught.value.EXIT_CODE
        assert BrowserCapture.UNAVAILABLE_CAUSE in str(caught.value)
        assert BrowserCapture.UNAVAILABLE_ACTION in str(caught.value)
        assert "browser" in caught.value.cause

    def test_close_is_safe_after_a_failed_initialize_and_twice(self, tmp_path: Path) -> None:
        browser = BrowserCapture([], executable=str(tmp_path / "no-such-chromium"))
        with pytest.raises(SECaptureUnavailableError):
            asyncio.run(browser.initialize())
        asyncio.run(browser.close())
        asyncio.run(browser.close())

    def test_a_capture_before_initialize_raises_unavailable(self, plain_page: Path, tmp_path: Path) -> None:
        request = self._make_request(tmp_path, plain_page)
        with pytest.raises(SECaptureUnavailableError):
            asyncio.run(BrowserCapture([request]).capture(request))

    def test_a_new_capture_has_no_outcome(self) -> None:
        assert BrowserCapture([]).outcomes == []

    def test_the_result_holds_no_date(self) -> None:
        names = set(CaptureResult.model_fields)
        assert not {name for name in names if "date" in name or "time" in name or name.endswith("_at")}

    def test_the_image_holds_no_time_chunk(self, chromium: None, moving_page: Path, tmp_path: Path) -> None:
        request = self._make_request(tmp_path, moving_page)
        self._capture(request)
        assert b"tIME" not in Path(request.output).read_bytes()
