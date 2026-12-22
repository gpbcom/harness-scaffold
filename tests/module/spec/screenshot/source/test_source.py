from __future__ import annotations

import re
from pathlib import Path
from typing import Dict

import pytest
from pydantic import JsonValue

from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.module.spec.screenshot.exception import SESpecScreenshotMockupMissing
from hscaffold.module.spec.screenshot.source.source import ScreenshotSources


def a_device(**changes: JsonValue) -> DeviceConfig:
    values: Dict[str, JsonValue] = {
        "name": "desktop",
        "width-px": 1440,
        "height-px": 900,
        "scale-factor": 1.0,
        "mobile": False,
    }
    values.update(changes)
    return DeviceConfig.model_validate(values)


def a_mockup(tmp_path: Path) -> Path:
    path = tmp_path / "mockup.html"
    path.write_bytes(b"<html><body>one</body></html>")
    return path


class TestScreenshotSources:
    def test_the_digest_is_sha256_and_64_hex_digits(self, tmp_path: Path) -> None:
        value = ScreenshotSources().digest(a_mockup(tmp_path), a_device(), "light", CaptureConfig())
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", value)

    def test_the_same_inputs_give_the_same_digest(self, tmp_path: Path) -> None:
        sources = ScreenshotSources()
        mockup = a_mockup(tmp_path)
        first = sources.digest(mockup, a_device(), "light", CaptureConfig())
        assert first == sources.digest(mockup, a_device(), "light", CaptureConfig())

    def test_the_mockup_bytes_change_the_digest(self, tmp_path: Path) -> None:
        sources = ScreenshotSources()
        mockup = a_mockup(tmp_path)
        before = sources.digest(mockup, a_device(), "light", CaptureConfig())
        mockup.write_bytes(b"<html><body>two</body></html>")
        assert sources.digest(mockup, a_device(), "light", CaptureConfig()) != before

    @pytest.mark.parametrize(
        "changes",
        [{"name": "wide"}, {"width-px": 1280}, {"height-px": 800}, {"scale-factor": 2.0}, {"mobile": True}],
    )
    def test_the_device_changes_the_digest(self, tmp_path: Path, changes: Dict[str, JsonValue]) -> None:
        sources = ScreenshotSources()
        mockup = a_mockup(tmp_path)
        before = sources.digest(mockup, a_device(), "light", CaptureConfig())
        assert sources.digest(mockup, a_device(**changes), "light", CaptureConfig()) != before

    def test_the_theme_changes_the_digest(self, tmp_path: Path) -> None:
        sources = ScreenshotSources()
        mockup = a_mockup(tmp_path)
        light = sources.digest(mockup, a_device(), "light", CaptureConfig())
        assert sources.digest(mockup, a_device(), "dark", CaptureConfig()) != light

    @pytest.mark.parametrize(
        "changes",
        [{"clock": "2027-02-01T10:00:00Z"}, {"locale": "fr"}, {"timezone": "Europe/Paris"}],
    )
    def test_the_capture_clock_locale_and_time_zone_change_the_digest(
        self, tmp_path: Path, changes: Dict[str, JsonValue]
    ) -> None:
        sources = ScreenshotSources()
        mockup = a_mockup(tmp_path)
        before = sources.digest(mockup, a_device(), "light", CaptureConfig())
        assert sources.digest(mockup, a_device(), "light", CaptureConfig.model_validate(changes)) != before

    def test_the_timeout_does_not_change_the_digest(self, tmp_path: Path) -> None:
        sources = ScreenshotSources()
        mockup = a_mockup(tmp_path)
        before = sources.digest(mockup, a_device(), "light", CaptureConfig.model_validate({"timeout-s": 30}))
        assert sources.digest(mockup, a_device(), "light", CaptureConfig.model_validate({"timeout-s": 90})) == before

    def test_a_missing_mockup_raises(self, tmp_path: Path) -> None:
        with pytest.raises(SESpecScreenshotMockupMissing):
            ScreenshotSources().digest(tmp_path / "missing.html", a_device(), "light", CaptureConfig())

    def test_a_folder_in_place_of_the_mockup_raises(self, tmp_path: Path) -> None:
        with pytest.raises(SESpecScreenshotMockupMissing):
            ScreenshotSources().digest(tmp_path, a_device(), "light", CaptureConfig())
