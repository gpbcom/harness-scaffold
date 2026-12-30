from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import Callable, List

import psutil
import pytest

from hscaffold.extension.adapter.capture.capture import Capture
from hscaffold.extension.adapter.capture.playwright.playwright import BrowserCapture
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureUnavailableError,
    SECaptureUnsupportedInterfaceError,
)
from hscaffold.model.extension.adapter.capture.settings.settings import CaptureSettings
from hscaffold.model.module.spec.capture.capability.capability import CaptureCapabilities
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.capture.request.request import CaptureRequest

MakeRequest = Callable[..., CaptureRequest]


class TestBrowserCaptureLifecycle:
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

    def test_capabilities_list_what_the_driver_captures(self) -> None:
        capabilities = BrowserCapture([]).capabilities()
        assert isinstance(capabilities, CaptureCapabilities)
        assert (capabilities.version_major, capabilities.version_minor) == (1, 1)
        assert set(capabilities.kinds) == {InterfaceKind.DESKTOP, InterfaceKind.MOBILE, InterfaceKind.WEB}
        assert {engine.value for engine in capabilities.engines} == {"browser", "electron", "tauri"}
        assert capabilities.origins == [CaptureOrigin.APPLICATION, CaptureOrigin.MOCK_UP]
        assert capabilities.features == []

    @pytest.mark.parametrize("origin", [CaptureOrigin.APPLICATION, CaptureOrigin.MOCK_UP])
    def test_capabilities_fit_a_web_browser_and_no_native_engine(self, origin: CaptureOrigin) -> None:
        capabilities = BrowserCapture([]).capabilities()
        assert capabilities.fits(InterfaceKind.WEB, InterfaceEngine("browser"), origin) is True
        assert capabilities.fits(InterfaceKind.DESKTOP, InterfaceEngine("native"), origin) is False

    def test_it_is_a_capture_of_the_first_interface_version(self) -> None:
        assert isinstance(BrowserCapture([]), Capture)
        assert BrowserCapture.INTERFACE_VERSION == "1"

    def test_a_new_capture_is_not_initialised_and_has_no_outcome_and_no_refusal(
        self, make_request: MakeRequest
    ) -> None:
        request = make_request("http://127.0.0.1:1/", origin=CaptureOrigin.APPLICATION)
        settings = CaptureSettings(executable="/opt/chromium", base_url="http://127.0.0.1:8000", limit=3)
        capture = BrowserCapture([request], settings)
        assert capture.requests == [request]
        assert capture.settings == settings
        assert capture.limit == 3
        assert capture.browser is None
        assert capture.playwright is None
        assert capture.outcomes == []
        assert capture.refusals == {}

    @pytest.mark.parametrize("origin", [CaptureOrigin.APPLICATION, CaptureOrigin.MOCK_UP])
    def test_an_engine_it_does_not_list_is_refused_before_anything_is_opened(
        self, origin: CaptureOrigin, make_request: MakeRequest
    ) -> None:
        request = make_request("http://127.0.0.1:1/", origin=origin, engine="native", kind=InterfaceKind.DESKTOP)
        capture = BrowserCapture([request])
        with pytest.raises(SECaptureUnsupportedInterfaceError):
            asyncio.run(capture.capture(request))
        assert capture.browser is None
        assert not Path(request.output).exists()

    @pytest.mark.parametrize("origin", [CaptureOrigin.APPLICATION, CaptureOrigin.MOCK_UP])
    def test_a_capture_before_initialize_raises_unavailable(
        self, origin: CaptureOrigin, make_request: MakeRequest
    ) -> None:
        request = make_request("http://127.0.0.1:1/", origin=origin)
        with pytest.raises(SECaptureUnavailableError):
            asyncio.run(BrowserCapture([request]).capture(request))

    def test_a_missing_executable_makes_initialize_raise_unavailable(self, tmp_path: Path) -> None:
        capture = BrowserCapture([], CaptureSettings(executable=str(tmp_path / "no-such-chromium")))
        with pytest.raises(SECaptureUnavailableError) as caught:
            asyncio.run(capture.initialize())
        assert caught.value.exit_code == caught.value.EXIT_CODE
        assert "browser" in caught.value.cause
        assert "hscaffold doctor" in caught.value.action

    @pytest.mark.parametrize("executable", ["no-such-chromium", sys.executable])
    def test_close_is_safe_after_a_failed_or_partial_initialize_and_twice(
        self, executable: str, tmp_path: Path
    ) -> None:
        path = executable if executable == sys.executable else str(tmp_path / executable)
        capture = BrowserCapture([], CaptureSettings(executable=path))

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
        capture = BrowserCapture([])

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
