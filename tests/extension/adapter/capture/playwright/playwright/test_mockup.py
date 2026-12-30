from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Callable, Optional, Tuple, Union

from hscaffold.extension.adapter.capture.playwright.playwright import BrowserCapture
from hscaffold.extension.adapter.capture.screen import ContentScreen
from hscaffold.model.core.config.interface.enums import InterfaceKind
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureError,
    SECaptureRefusedError,
    SECaptureTargetUnreachableError,
    SECaptureTimeoutError,
)
from hscaffold.model.module.spec.capture.request.request import CaptureRequest
from hscaffold.model.module.spec.capture.result.result import CaptureResult
from hscaffold.model.module.spec.mockup.privacy.enums import PrivacyKind
from hscaffold.model.module.spec.mockup.privacy.finding.finding import PrivacyFinding
from hscaffold.module.spec.mockup.privacy.privacy import PrivacyScan

MakeRequest = Callable[..., CaptureRequest]
PngSize = Callable[[Path], Tuple[int, int]]
FirstPixel = Callable[[Path], Tuple[int, ...]]


class TestMockUpCapture:
    def _outcome(
        self, request: CaptureRequest, screen: Optional[ContentScreen] = None
    ) -> Union[CaptureResult, SECaptureError]:
        capture = BrowserCapture([request], screen=screen)
        asyncio.run(capture.execute())
        return capture.outcomes[0]

    def _capture(self, request: CaptureRequest) -> CaptureResult:
        outcome = self._outcome(request)
        if not isinstance(outcome, CaptureResult):
            raise outcome
        return outcome

    def test_the_png_of_a_desktop_device_is_the_size_of_its_viewport(
        self, chromium: None, plain_page: Path, make_request: MakeRequest, png_size: PngSize
    ) -> None:
        request = make_request(str(plain_page))
        result = self._capture(request)
        assert png_size(Path(request.output)) == (800, 600)
        assert (result.width_px, result.height_px) == (800, 600)
        assert result.output == request.output

    def test_a_mobile_device_gives_the_width_of_its_viewport(
        self, chromium: None, plain_page: Path, make_request: MakeRequest, png_size: PngSize
    ) -> None:
        request = make_request(str(plain_page), width_px=390, height_px=844, mobile=True, kind=InterfaceKind.MOBILE)
        self._capture(request)
        assert png_size(Path(request.output))[0] == 390

    def test_a_scale_factor_of_two_doubles_the_size(
        self, chromium: None, plain_page: Path, make_request: MakeRequest, png_size: PngSize
    ) -> None:
        request = make_request(str(plain_page), scale_factor=2.0)
        result = self._capture(request)
        assert png_size(Path(request.output)) == (1600, 1200)
        assert (result.width_px, result.height_px) == (1600, 1200)

    def test_the_result_names_the_browser_the_system_and_the_digest(
        self, chromium: None, plain_page: Path, make_request: MakeRequest
    ) -> None:
        result = self._capture(make_request(str(plain_page)))
        assert result.browser.startswith("chromium ")
        assert result.system == result.system.lower() != ""
        assert result.digest.startswith("sha256:")
        assert len(result.digest) == len("sha256:") + 64
        assert result.blocked_requests == []

    def test_the_same_request_twice_gives_identical_files_and_digests(
        self, chromium: None, moving_page: Path, make_request: MakeRequest
    ) -> None:
        first = make_request(str(moving_page), output="first.png")
        second = make_request(str(moving_page), output="second.png")
        first_result = self._capture(first)
        second_result = self._capture(second)
        assert Path(first.output).read_bytes() == Path(second.output).read_bytes()
        assert first_result.digest == second_result.digest

    def test_the_light_and_the_dark_themes_differ_and_the_dark_one_is_dark(
        self, chromium: None, themed_page: Path, make_request: MakeRequest, first_pixel: FirstPixel
    ) -> None:
        light = make_request(str(themed_page), output="light.png", theme="light")
        dark = make_request(str(themed_page), output="dark.png", theme="dark")
        light_result = self._capture(light)
        dark_result = self._capture(dark)
        assert light_result.digest != dark_result.digest
        assert sum(first_pixel(Path(light.output))[:3]) > 600
        assert sum(first_pixel(Path(dark.output))[:3]) < 100

    def test_a_remote_resource_is_blocked_and_listed_and_the_page_is_captured(
        self, chromium: None, remote_page: Path, make_request: MakeRequest
    ) -> None:
        request = make_request(str(remote_page))
        result = self._capture(request)
        assert "https://example.com/x.png" in result.blocked_requests
        assert Path(request.output).is_file()

    def test_a_missing_target_raises_target_unreachable(
        self, chromium: None, tmp_path: Path, make_request: MakeRequest
    ) -> None:
        request = make_request(str(tmp_path / "absent.html"))
        assert isinstance(self._outcome(request), SECaptureTargetUnreachableError)
        assert not Path(request.output).exists()

    def test_a_page_that_never_settles_raises_a_timeout(
        self, chromium: None, write_page: Callable[..., Path], make_request: MakeRequest
    ) -> None:
        page = write_page("loop.html", "<script>while(true){}</script>")
        request = make_request(str(page), timeout_s=1)
        assert isinstance(self._outcome(request), SECaptureTimeoutError)
        assert not Path(request.output).exists()

    def test_a_page_refused_by_the_screen_writes_no_file_and_keeps_its_findings(
        self, chromium: None, leaking_page: Path, make_request: MakeRequest
    ) -> None:
        request = make_request(str(leaking_page))
        capture = BrowserCapture([request], screen=PrivacyScan())
        asyncio.run(capture.execute())
        assert isinstance(capture.outcomes[0], SECaptureRefusedError)
        assert not Path(request.output).exists()
        assert capture.refusals == {
            request.output: [PrivacyFinding(kind=PrivacyKind.EMAIL, text="jane.doe@acme-corp.com")]
        }

    def test_without_a_screen_no_page_is_refused(
        self, chromium: None, leaking_page: Path, make_request: MakeRequest
    ) -> None:
        request = make_request(str(leaking_page))
        self._capture(request)
        assert Path(request.output).is_file()

    def test_the_result_holds_no_date(self) -> None:
        names = set(CaptureResult.model_fields)
        assert not {name for name in names if "date" in name or "time" in name or name.endswith("_at")}

    def test_the_image_holds_no_time_chunk(self, chromium: None, moving_page: Path, make_request: MakeRequest) -> None:
        request = make_request(str(moving_page))
        self._capture(request)
        assert b"tIME" not in Path(request.output).read_bytes()
