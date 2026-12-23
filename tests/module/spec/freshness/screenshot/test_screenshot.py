from __future__ import annotations

import struct
import zlib
from pathlib import Path
from typing import ClassVar, Dict, List, Optional, Tuple

import pytest

from hscaffold.model.core.config.interface.capture.config import CaptureConfig
from hscaffold.model.core.config.interface.config import InterfaceConfig
from hscaffold.model.core.config.interface.device.config import DeviceConfig
from hscaffold.model.module.spec.capture.enums import CaptureOrigin
from hscaffold.model.module.spec.freshness.enums import FreshnessCheck, FreshnessProblem, FreshnessStatus
from hscaffold.model.module.spec.freshness.finding.finding import FreshnessFinding
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.screenshot.manifest.entry.entry import ScreenshotEntry
from hscaffold.model.module.spec.screenshot.manifest.manifest import ScreenshotManifest
from hscaffold.model.module.spec.screenshot.screenshot import Screenshot
from hscaffold.module.spec.freshness.screenshot.screenshot import ScreenshotFreshness
from hscaffold.module.spec.screenshot.manifest.manifest import ScreenshotManifestFile
from hscaffold.module.spec.screenshot.source.source import ScreenshotSources


class TestScreenshotFreshness:
    SCREEN: ClassVar[str] = "S-F6-01"
    MOCKUPS: ClassVar[str] = "docs/specs/04-ux/mockups"
    SHOTS: ClassVar[str] = "docs/specs/04-ux/screenshots"
    MANIFEST: ClassVar[str] = "docs/specs/04-ux/screenshots/gui-manifest.json"
    HINT: ClassVar[str] = "hscaffold spec gui screenshots --screen S-F6-01"
    MANIFEST_HINT: ClassVar[str] = "hscaffold spec gui screenshots"
    NATIVE_MESSAGE: ClassVar[str] = "not captured: native toolkit, see Q13"
    WIDTH_PX: ClassVar[int] = 800
    HEIGHT_PX: ClassVar[int] = 600

    @staticmethod
    def an_interface(kind: str = "web", engine: Optional[str] = None) -> InterfaceConfig:
        data: Dict[str, str] = {"name": "backoffice", "kind": kind}
        if engine is not None:
            data["engine"] = engine
        return InterfaceConfig.model_validate(data)

    @staticmethod
    def a_device() -> DeviceConfig:
        cls = TestScreenshotFreshness
        return DeviceConfig.model_validate({"name": "desktop", "width-px": cls.WIDTH_PX, "height-px": cls.HEIGHT_PX})

    @staticmethod
    def a_mockup(state: str = "loaded") -> Mockup:
        cls = TestScreenshotFreshness
        return Mockup(
            path=f"{cls.MOCKUPS}/s-f6-01-{state}-desktop.html",
            screen=cls.SCREEN,
            state=state,
            interface="backoffice",
            device="desktop",
            persona="U1",
            sources=f"sha256:{'0' * 64}",
            generated_by="hscaffold 1.2.3",
        )

    @staticmethod
    def draw(root: Path, mockup: Mockup, body: str = "first") -> None:
        target = root / mockup.path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f"<!DOCTYPE html>\n<html><body>{body}</body></html>\n", encoding="utf-8")

    @staticmethod
    def a_shot(root: Path, state: str = "loaded", theme: str = "light") -> Screenshot:
        cls = TestScreenshotFreshness
        mockup = cls.a_mockup(state)
        if not (root / mockup.path).is_file():
            cls.draw(root, mockup)
        capture = CaptureConfig.model_validate({})
        return Screenshot(
            path=f"{cls.SHOTS}/s-f6-01-{state}-desktop-{theme}.png",
            origin=CaptureOrigin.MOCK_UP,
            screen=cls.SCREEN,
            state=state,
            persona="U1",
            interface="backoffice",
            device="desktop",
            theme=theme,
            mockup=mockup.path,
            sources=ScreenshotSources().digest(root / mockup.path, cls.a_device(), theme, capture),
        )

    @staticmethod
    def png(width: int, height: int) -> bytes:
        header = b"IHDR" + struct.pack(">II", width, height) + bytes([8, 2, 0, 0, 0])
        return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + header + struct.pack(">I", zlib.crc32(header))

    @staticmethod
    def picture(root: Path, shot: Screenshot, data: Optional[bytes] = None) -> None:
        cls = TestScreenshotFreshness
        target = root / shot.path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data if data is not None else cls.png(cls.WIDTH_PX, cls.HEIGHT_PX))

    @staticmethod
    def an_entry(shot: Screenshot) -> ScreenshotEntry:
        cls = TestScreenshotFreshness
        return ScreenshotEntry(
            path=shot.path,
            screen=shot.screen,
            state=shot.state,
            persona=shot.persona,
            device=shot.device,
            theme=shot.theme,
            sources=shot.sources,
            width_px=cls.WIDTH_PX,
            height_px=cls.HEIGHT_PX,
            digest=f"sha256:{'1' * 64}",
            browser="chromium 1.0",
            system="linux",
        )

    @staticmethod
    def record(root: Path, shots: List[Screenshot]) -> None:
        cls = TestScreenshotFreshness
        entries = [cls.an_entry(shot) for shot in shots]
        (root / cls.SHOTS).mkdir(parents=True, exist_ok=True)
        ScreenshotManifestFile().write(root / cls.MANIFEST, ScreenshotManifest(version=1, entries=entries))

    @staticmethod
    def taken(root: Path, *themes: str) -> List[Screenshot]:
        cls = TestScreenshotFreshness
        shots = [cls.a_shot(root, theme=theme) for theme in themes]
        for shot in shots:
            cls.picture(root, shot)
        cls.record(root, shots)
        return shots

    @staticmethod
    def judge(
        root: Path,
        shots: List[Screenshot],
        stale: Tuple[str, ...] = (),
        interface: Optional[InterfaceConfig] = None,
    ) -> List[FreshnessFinding]:
        cls = TestScreenshotFreshness
        shown = interface if interface is not None else cls.an_interface()
        targets = [(shot, shown, cls.a_device()) for shot in shots]
        return ScreenshotFreshness(root).judge(targets, root / cls.MANIFEST, list(stale))

    @staticmethod
    def a_finding(shot: Screenshot, problem: FreshnessProblem, message: str) -> FreshnessFinding:
        return FreshnessFinding(
            status=FreshnessStatus.FAIL,
            check=FreshnessCheck.SCREENSHOT,
            problem=problem,
            screen=shot.screen,
            state=shot.state,
            persona=shot.persona,
            device=shot.device,
            theme=shot.theme,
            path=shot.path,
            message=message,
            hint=TestScreenshotFreshness.HINT,
        )

    @staticmethod
    def snapshot(root: Path) -> Dict[str, Tuple[bytes, int]]:
        return {
            path.relative_to(root).as_posix(): (path.read_bytes(), path.stat().st_mtime_ns)
            for path in root.rglob("*")
            if path.is_file()
        }

    def test_a_fresh_screenshot_gives_no_finding_and_nothing_is_written(self, tmp_path: Path) -> None:
        shots = self.taken(tmp_path, "light", "dark")
        before = self.snapshot(tmp_path)

        assert self.judge(tmp_path, shots) == []
        assert self.snapshot(tmp_path) == before

    def test_a_missing_dark_screenshot_fails_naming_the_screen_state_device_and_theme(self, tmp_path: Path) -> None:
        light, dark = self.taken(tmp_path, "light", "dark")
        (tmp_path / dark.path).unlink()

        findings = self.judge(tmp_path, [light, dark])

        assert findings == [self.a_finding(dark, FreshnessProblem.MISSING, f"The screenshot {dark.path} is missing.")]
        assert (findings[0].screen, findings[0].state, findings[0].device, findings[0].theme) == (
            "S-F6-01",
            "loaded",
            "desktop",
            "dark",
        )

    def test_a_changed_mock_up_makes_its_screenshot_stale(self, tmp_path: Path) -> None:
        self.taken(tmp_path, "light")
        self.draw(tmp_path, self.a_mockup(), body="changed")
        shot = self.a_shot(tmp_path)

        assert self.judge(tmp_path, [shot]) == [
            self.a_finding(
                shot,
                FreshnessProblem.STALE,
                f"The screenshot {shot.path} is stale: its mock-up or the capture settings changed.",
            )
        ]

    def test_a_screenshot_with_no_entry_in_the_manifest_is_stale(self, tmp_path: Path) -> None:
        shot = self.a_shot(tmp_path)
        self.picture(tmp_path, shot)
        self.record(tmp_path, [])

        assert self.judge(tmp_path, [shot]) == [
            self.a_finding(
                shot,
                FreshnessProblem.STALE,
                f"The screenshot {shot.path} is stale: its mock-up or the capture settings changed.",
            )
        ]

    def test_only_the_screenshots_of_a_stale_mock_up_are_stale(self, tmp_path: Path) -> None:
        loaded = self.a_shot(tmp_path, state="loaded")
        empty = self.a_shot(tmp_path, state="empty")
        for shot in (loaded, empty):
            self.picture(tmp_path, shot)
        self.record(tmp_path, [loaded, empty])

        assert self.judge(tmp_path, [loaded, empty], stale=(loaded.mockup,)) == [
            self.a_finding(
                loaded,
                FreshnessProblem.STALE,
                f"The screenshot {loaded.path} is stale: its mock-up {loaded.mockup} is stale.",
            )
        ]

    @pytest.mark.parametrize(
        ("content", "problem", "message"),
        [
            (None, FreshnessProblem.MISSING, "The manifest docs/specs/04-ux/screenshots/gui-manifest.json is missing."),
            (
                "not json\n",
                FreshnessProblem.UNREADABLE,
                "The manifest docs/specs/04-ux/screenshots/gui-manifest.json cannot be read.",
            ),
        ],
    )
    def test_a_manifest_that_cannot_be_used_is_named_and_every_screenshot_is_stale(
        self, tmp_path: Path, content: Optional[str], problem: FreshnessProblem, message: str
    ) -> None:
        shots = self.taken(tmp_path, "light", "dark")
        manifest = tmp_path / self.MANIFEST
        if content is None:
            manifest.unlink()
        else:
            manifest.write_text(content, encoding="utf-8")

        findings = self.judge(tmp_path, shots)

        assert findings == [
            FreshnessFinding(
                status=FreshnessStatus.FAIL,
                check=FreshnessCheck.MANIFEST,
                problem=problem,
                path=self.MANIFEST,
                message=message,
                hint=self.MANIFEST_HINT,
            ),
            *[
                self.a_finding(
                    shot,
                    FreshnessProblem.STALE,
                    f"The screenshot {shot.path} is stale: the manifest {self.MANIFEST} cannot be used.",
                )
                for shot in shots
            ],
        ]

    def test_a_screenshot_of_another_size_is_reported_with_both_sizes(self, tmp_path: Path) -> None:
        shots = self.taken(tmp_path, "light")
        self.picture(tmp_path, shots[0], self.png(640, 480))

        assert self.judge(tmp_path, shots) == [
            self.a_finding(
                shots[0],
                FreshnessProblem.WRONG_SIZE,
                f"The screenshot {shots[0].path} is 640x480 px, not 800x600 px.",
            )
        ]

    def test_a_screenshot_that_is_not_a_png_is_unreadable(self, tmp_path: Path) -> None:
        shots = self.taken(tmp_path, "light")
        self.picture(tmp_path, shots[0], b"GIF89a, which is no PNG file at all")

        assert self.judge(tmp_path, shots) == [
            self.a_finding(shots[0], FreshnessProblem.UNREADABLE, f"The screenshot {shots[0].path} is not a PNG file.")
        ]

    @pytest.mark.parametrize(("kind", "engine"), [("web", "native"), ("desktop", None)])
    def test_a_native_interface_gives_only_notes(self, tmp_path: Path, kind: str, engine: Optional[str]) -> None:
        light = self.a_shot(tmp_path, theme="light")
        dark = self.a_shot(tmp_path, theme="dark")

        findings = self.judge(tmp_path, [light, dark], interface=self.an_interface(kind, engine))

        assert findings == [
            FreshnessFinding(
                status=FreshnessStatus.NOTE,
                check=FreshnessCheck.SCREENSHOT,
                problem=FreshnessProblem.NOT_CAPTURED,
                screen=shot.screen,
                state=shot.state,
                persona=shot.persona,
                device=shot.device,
                theme=shot.theme,
                path=shot.path,
                message=self.NATIVE_MESSAGE,
            )
            for shot in (light, dark)
        ]

    @pytest.mark.parametrize(
        ("kind", "engine", "native"),
        [
            ("web", "native", True),
            ("desktop", "native", True),
            ("desktop", None, True),
            ("desktop", "electron", False),
            ("desktop", "tauri", False),
            ("web", None, False),
            ("mobile", None, False),
        ],
    )
    def test_an_interface_is_native_by_its_engine_or_as_a_desktop_without_one(
        self, tmp_path: Path, kind: str, engine: Optional[str], native: bool
    ) -> None:
        assert ScreenshotFreshness(tmp_path).is_native(self.an_interface(kind, engine)) is native

    def test_a_missing_mock_up_gives_one_missing_screenshot_per_theme(self, tmp_path: Path) -> None:
        mockup = self.a_mockup()

        findings = ScreenshotFreshness(tmp_path).missing(mockup, self.an_interface())

        assert findings == [
            FreshnessFinding(
                status=FreshnessStatus.FAIL,
                check=FreshnessCheck.SCREENSHOT,
                problem=FreshnessProblem.MISSING,
                screen=mockup.screen,
                state=mockup.state,
                persona=mockup.persona,
                device=mockup.device,
                theme=theme,
                message=f"The screenshot of {mockup.path} in the {theme} theme is missing, as its mock-up is.",
                hint=self.HINT,
            )
            for theme in ("light", "dark")
        ]

    def test_a_missing_mock_up_of_a_native_interface_gives_one_note_per_theme(self, tmp_path: Path) -> None:
        mockup = self.a_mockup()

        findings = ScreenshotFreshness(tmp_path).missing(mockup, self.an_interface("desktop"))

        assert findings == [
            FreshnessFinding(
                status=FreshnessStatus.NOTE,
                check=FreshnessCheck.SCREENSHOT,
                problem=FreshnessProblem.NOT_CAPTURED,
                screen=mockup.screen,
                state=mockup.state,
                persona=mockup.persona,
                device=mockup.device,
                theme=theme,
                message=self.NATIVE_MESSAGE,
            )
            for theme in ("light", "dark")
        ]

    def test_the_size_of_a_png_is_read_from_its_header(self, tmp_path: Path) -> None:
        path = tmp_path / "picture.png"
        path.write_bytes(self.png(1440, 900))

        assert ScreenshotFreshness(tmp_path).size(path) == (1440, 900)

    @pytest.mark.parametrize(
        "content",
        [None, b"", b"\x89PNG\r\n\x1a\n", b"GIF89a, which is no PNG file at all"],
        ids=["no-file", "empty", "too-short", "other-signature"],
    )
    def test_the_size_of_what_is_not_a_png_is_none(self, tmp_path: Path, content: Optional[bytes]) -> None:
        path = tmp_path / "picture.png"
        if content is not None:
            path.write_bytes(content)

        assert ScreenshotFreshness(tmp_path).size(path) is None
