from __future__ import annotations

from pathlib import Path
from typing import Optional

import pytest

from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.enums import InterfaceEngine, InterfaceKind
from hscaffold.model.module.adoption.capture.shot.shot import ApplicationShot
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.module.adoption.capture.exception import SEAdoptionCaptureSourceError
from hscaffold.module.adoption.capture.request.request import ApplicationRequestBuilder
from hscaffold.module.spec.screenshot.file.file import ScreenshotFile


class TestApplicationRequestBuilder:
    BASE_URL = "http://127.0.0.1:8000"

    def _interface(self, kind: str = "web", engine: Optional[str] = None) -> InterfaceConfig:
        return InterfaceConfig.model_validate(
            {
                "name": "backoffice",
                "kind": kind,
                "engine": engine,
                "devices": [
                    {"name": "mobile", "width-px": 390, "height-px": 844, "mobile": True},
                    {"name": "desktop", "width-px": 800, "height-px": 600},
                ],
                "themes": ["light", "dark"],
            }
        )

    def _shot(self, device: str = "desktop") -> ApplicationShot:
        return ApplicationShot(
            path=f"docs/shots/application/users-empty-{device}-dark.png",
            screen="Users",
            route="/users",
            state="empty",
            account=None,
            interface="backoffice",
            device=device,
            theme="dark",
            sources="sha256:" + "a" * 64,
        )

    @pytest.mark.parametrize("base_url", [BASE_URL, BASE_URL + "/"])
    def test_the_target_joins_the_base_url_and_the_route_with_one_slash(self, tmp_path: Path, base_url: str) -> None:
        builder = ApplicationRequestBuilder(tmp_path, base_url)
        assert builder.target("/users") == "http://127.0.0.1:8000/users"

    def test_a_request_names_the_application_the_shot_and_the_settings(self, tmp_path: Path) -> None:
        capture = CaptureConfig.model_validate(
            {"clock": "2027-02-01T10:00:00Z", "locale": "fr-CA", "timezone": "Europe/Paris", "timeout-s": 12}
        )
        shot = self._shot()
        interface = self._interface()
        request = ApplicationRequestBuilder(tmp_path, self.BASE_URL).request(shot, interface, capture)
        assert request.origin == CaptureOrigin.APPLICATION
        assert (request.interface, request.kind, request.engine) == (
            "backoffice",
            InterfaceKind.WEB,
            InterfaceEngine.BROWSER,
        )
        assert request.target == "http://127.0.0.1:8000/users"
        assert (request.screen, request.state, request.theme) == ("Users", "empty", "dark")
        assert (request.locale, request.timezone, request.clock, request.timeout_s) == (
            "fr-CA",
            "Europe/Paris",
            "2027-02-01T10:00:00Z",
            12,
        )

    @pytest.mark.parametrize("name", ["mobile", "desktop"])
    def test_a_request_holds_the_device_whose_name_matches(self, tmp_path: Path, name: str) -> None:
        interface = self._interface()
        builder = ApplicationRequestBuilder(tmp_path, self.BASE_URL)
        request = builder.request(self._shot(name), interface, CaptureConfig())
        assert request.device == next(device for device in interface.devices if device.name == name)

    def test_a_request_takes_the_kind_and_engine_of_the_interface(self, tmp_path: Path) -> None:
        interface = self._interface(kind="desktop", engine="electron")
        builder = ApplicationRequestBuilder(tmp_path, self.BASE_URL)
        request = builder.request(self._shot(), interface, CaptureConfig())
        assert (request.kind, request.engine) == (InterfaceKind.DESKTOP, InterfaceEngine.ELECTRON)

    def test_the_output_is_the_staging_file_of_the_screenshot(self, tmp_path: Path) -> None:
        shot = self._shot()
        builder = ApplicationRequestBuilder(tmp_path, self.BASE_URL)
        request = builder.request(shot, self._interface(), CaptureConfig())
        assert request.output == str(ScreenshotFile().staging(tmp_path / shot.path))

    def test_a_shot_of_an_unknown_device_is_refused(self, tmp_path: Path) -> None:
        builder = ApplicationRequestBuilder(tmp_path, self.BASE_URL)
        with pytest.raises(SEAdoptionCaptureSourceError):
            builder.request(self._shot("tablet"), self._interface(), CaptureConfig())
