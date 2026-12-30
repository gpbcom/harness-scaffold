from __future__ import annotations

import sys
from pathlib import Path
from typing import Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.adapter.capture.exception import (
    SECaptureDriverUnknownError,
    SECaptureUnavailableError,
)
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.screenshot.enums import ScreenshotOutcome, ScreenshotReportFormat
from hscaffold.module.spec.screenshot.screenshot import SpecScreenshots
from tests.extension.registry.throw_away_package import ThrowAwayPackage
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.screenshot.helpers import ScreenshotProject


class TestSpecScreenshots:
    @pytest.mark.usefixtures("chromium")
    def test_two_screens_of_three_states_on_two_devices_in_two_themes_give_24_screenshots(self, tmp_path: Path) -> None:
        project = ScreenshotProject(tmp_path)

        code = project.take()

        assert code == ExitCode.SUCCESS
        assert [path.name for path in project.pngs()] == project.names()
        assert all(path.parent == project.shots / "f06" for path in project.pngs())
        assert len(project.entries()) == 24
        assert project.outcomes(ScreenshotOutcome.WRITTEN.value) == project.names()

    @pytest.mark.usefixtures("chromium")
    def test_a_second_run_changes_no_file_and_keeps_every_screenshot(self, tmp_path: Path) -> None:
        project = ScreenshotProject(tmp_path)
        project.take()
        before = project.snapshot()

        code = project.take()

        assert code == ExitCode.SUCCESS
        assert project.snapshot() == before
        assert len(before) == 25
        assert project.outcomes(ScreenshotOutcome.KEPT.value) == project.names()

    @pytest.mark.usefixtures("chromium")
    def test_changing_one_mock_up_redraws_only_its_two_screenshots(self, tmp_path: Path) -> None:
        project = ScreenshotProject(tmp_path)
        project.take()
        before = project.snapshot()
        project.write_mockup(project.FIRST, "empty", "mobile", extra="<p>Another sentence.</p>\n")

        code = project.take()

        changed = sorted(project.name(project.FIRST, "empty", "mobile", theme) for theme in project.THEMES)
        assert code == ExitCode.SUCCESS
        assert len(project.outcomes(ScreenshotOutcome.WRITTEN.value)) == 2
        assert len(project.outcomes(ScreenshotOutcome.KEPT.value)) == 22
        after = project.snapshot()
        assert all(after[name] != before[name] for name in changed)
        assert all(after[name] == before[name] for name in before if name not in [*changed, "gui-manifest.json"])

    @pytest.mark.usefixtures("chromium")
    def test_a_mobile_screenshot_is_as_wide_as_its_device(self, tmp_path: Path) -> None:
        project = ScreenshotProject(tmp_path)

        project.take()

        mobile = [path for path in project.pngs() if "-mobile-" in path.name]
        desktop = [path for path in project.pngs() if "-desktop-" in path.name]
        assert len(mobile) == 12
        assert {project.size(path)[0] for path in mobile} == {project.MOBILE_WIDTH_PX}
        assert {project.size(path)[0] for path in desktop} == {800}

    @pytest.mark.usefixtures("chromium")
    def test_a_dark_screenshot_differs_from_the_light_one_and_starts_dark(self, tmp_path: Path) -> None:
        project = ScreenshotProject(tmp_path)

        project.take()

        light = project.shots / "f06" / project.name(project.FIRST, "normal", "desktop", "light")
        dark = project.shots / "f06" / project.name(project.FIRST, "normal", "desktop", "dark")
        assert light.read_bytes() != dark.read_bytes()
        assert sum(project.first_pixel(dark)) < 3 * 64
        assert sum(project.first_pixel(light)) > 3 * 192

    @pytest.mark.usefixtures("chromium")
    @pytest.mark.parametrize("engine", [None, "native"])
    def test_a_native_desktop_interface_is_not_captured_and_the_run_succeeds(
        self, tmp_path: Path, engine: Optional[str]
    ) -> None:
        project = ScreenshotProject(tmp_path, kind="desktop", engine=engine)

        code = project.take()

        assert code == ExitCode.SUCCESS
        assert project.pngs() == []
        assert project.outcomes(ScreenshotOutcome.NOT_CAPTURED.value) == project.names()
        assert all(item["message"] == SpecScreenshots.NATIVE_MESSAGE for item in project.results)

    @pytest.mark.parametrize("variant", ["no-gui", "no-interface"])
    def test_a_project_with_no_graphical_interface_prints_the_off_message_and_writes_nothing(
        self, tmp_path: Path, variant: str
    ) -> None:
        project = ScreenshotProject(tmp_path, gui=variant != "no-gui", interface=False)

        code = project.take(report_format=ScreenshotReportFormat.TEXT)

        assert code == ExitCode.SUCCESS
        assert SpecScreenshots.OFF_MESSAGE in project.output
        assert not project.shots.exists()
        assert not (project.root / "docs/specs/04-ux/screenshots").exists()

    def test_a_browser_that_does_not_exist_is_refused_with_the_usage_exit_code(self, tmp_path: Path) -> None:
        project = ScreenshotProject(tmp_path)

        with pytest.raises(SECaptureUnavailableError) as raised:
            project.take(browser_path=str(tmp_path / "no-such-chromium"))

        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert not project.written()

    @pytest.mark.usefixtures("chromium")
    def test_a_mock_up_showing_a_real_looking_email_address_is_not_saved(self, tmp_path: Path) -> None:
        project = ScreenshotProject(tmp_path)
        project.path(project.SECOND, "error", "desktop").write_text(project.LEAKING_HTML, encoding="utf-8")

        code = project.take()

        leaked = sorted(project.name(project.SECOND, "error", "desktop", theme) for theme in project.THEMES)
        assert code == ExitCode.FAILURE
        assert project.outcomes(ScreenshotOutcome.FAILED.value) == leaked
        assert len(project.outcomes(ScreenshotOutcome.WRITTEN.value)) == 22
        assert not any(name in [path.name for path in project.pngs()] for name in leaked)
        assert all(Path(str(entry["path"])).name not in leaked for entry in project.entries())

    @pytest.mark.usefixtures("chromium")
    def test_the_device_filter_keeps_only_the_screenshots_of_that_device(self, tmp_path: Path) -> None:
        project = ScreenshotProject(tmp_path)

        code = project.take(device="mobile")

        assert code == ExitCode.SUCCESS
        assert len(project.pngs()) == 12
        assert all("-mobile-" in path.name for path in project.pngs())
        assert len(project.results) == 12

    @pytest.mark.usefixtures("chromium")
    def test_the_theme_filter_keeps_only_the_screenshots_of_that_theme(self, tmp_path: Path) -> None:
        project = ScreenshotProject(tmp_path)

        code = project.take(theme="dark")

        assert code == ExitCode.SUCCESS
        assert len(project.pngs()) == 12
        assert all(path.name.endswith("-dark.png") for path in project.pngs())
        assert len(project.results) == 12

    @pytest.mark.usefixtures("chromium")
    def test_a_screenshot_is_kept_as_it_is_without_force_and_redrawn_with_it(self, tmp_path: Path) -> None:
        project = ScreenshotProject(tmp_path)
        project.take()
        target = project.shots / "f06" / project.name(project.FIRST, "normal", "mobile", "light")
        original = target.read_bytes()
        target.write_bytes(b"not a picture")

        project.take()
        untouched = target.read_bytes()
        code = project.take(force=True)

        assert untouched == b"not a picture"
        assert code == ExitCode.SUCCESS
        assert target.read_bytes() == original
        assert project.outcomes(ScreenshotOutcome.WRITTEN.value) == [target.name]
        assert len(project.outcomes(ScreenshotOutcome.KEPT.value)) == 23

    @pytest.mark.usefixtures("chromium")
    def test_a_missing_mock_up_is_a_problem_that_names_its_state_and_the_others_are_taken(self, tmp_path: Path) -> None:
        project = ScreenshotProject(tmp_path)
        project.path(project.FIRST, "empty", "mobile").unlink()

        code = project.take()

        assert code == ExitCode.FAILURE
        assert len(project.pngs()) == 22
        assert len(project.problems) == 1
        assert "is missing" in project.problems[0]
        assert "empty" in project.problems[0]
        assert project.path(project.FIRST, "empty", "mobile").name in project.problems[0]

    @pytest.mark.usefixtures("chromium")
    def test_the_screenshots_folder_of_harness_yaml_is_honoured(self, tmp_path: Path) -> None:
        project = ScreenshotProject(tmp_path, folder="docs/shots")

        code = project.take()

        assert code == ExitCode.SUCCESS
        assert project.shots == project.root / "docs/shots"
        assert [path.name for path in project.pngs()] == project.names()
        assert all(path.parent == project.shots / "f06" for path in project.pngs())
        assert project.manifest().is_file()
        assert not (project.root / "docs/specs/04-ux/screenshots").exists()

    @pytest.mark.parametrize("section", ["", "  capture:\n    locale: en-GB\n"])
    def test_a_run_with_no_capture_driver_set_uses_the_playwright_driver(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, section: str
    ) -> None:
        (tmp_path / "work").mkdir()
        project = ScreenshotProject(tmp_path / "work")
        with (project.root / "harness.yaml").open("a", encoding="utf-8") as file:
            file.write(section)
        site = tmp_path / "site"
        site.mkdir()
        module = "stand_in_playwright_driver"
        source = (
            "from hscaffold.extension.adapter.capture.capture import Capture\n"
            "from hscaffold.model.extension.adapter.capture.exception import SECaptureUnavailableError\n"
            "class StandInPlaywright(Capture):\n"
            "    def capabilities(self):\n"
            "        return None\n"
            "    async def initialize(self):\n"
            '        raise SECaptureUnavailableError("The stand-in playwright driver ran.", "None.")\n'
            "    async def capture(self, request):\n"
            "        return None\n"
            "    async def close(self):\n"
            "        return None\n"
        )
        package = ThrowAwayPackage(site, "stand-in-playwright").module(module, source)
        package.declare("hscaffold.captures", "playwright", f"{module}:StandInPlaywright").install()
        monkeypatch.syspath_prepend(str(site))
        flow = SpecScreenshots(
            ScopeRoots(project=project.root, home=project.home),
            project.VERSION,
            console=TerminalConsole(probe=TtyProbe(interactive=False)),
            registry=Registry(paths=[str(site)]),
        )

        try:
            with pytest.raises(SECaptureUnavailableError) as raised:
                flow.screenshots()
        finally:
            sys.modules.pop(module, None)

        assert raised.value.cause == "The stand-in playwright driver ran."
        assert not project.written()

    def test_a_capture_driver_that_no_package_registers_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        (tmp_path / "work").mkdir()
        project = ScreenshotProject(tmp_path / "work")
        with (project.root / "harness.yaml").open("a", encoding="utf-8") as file:
            file.write("  capture:\n    driver: no-such-driver\n")
        site = tmp_path / "site"
        site.mkdir()
        package = ThrowAwayPackage(site, "other-capture")
        package.declare("hscaffold.captures", "other-driver", "other_capture:OtherCapture").install()
        flow = SpecScreenshots(
            ScopeRoots(project=project.root, home=project.home),
            project.VERSION,
            console=TerminalConsole(probe=TtyProbe(interactive=False)),
            registry=Registry(paths=[str(site)]),
        )

        with pytest.raises(SECaptureDriverUnknownError) as raised:
            flow.screenshots()

        message = f"{raised.value.cause} {raised.value.action}"
        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert "gui.capture.driver" in message
        assert "no-such-driver" in message
        assert "other-driver" in message
        assert "the package that registers 'no-such-driver' under hscaffold.captures" in message
        assert not project.written()
        assert not project.manifest().exists()
