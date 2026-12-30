from __future__ import annotations

import asyncio
import re
from pathlib import Path
from typing import List

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.capture.playwright.playwright import BrowserCapture
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.adapter.capture.exception import SECaptureDriverUnknownError
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.spec.mockup.enums import MockupOutcome
from hscaffold.module.spec.mockup.browser.factory.factory import MockupBrowserFactory
from hscaffold.module.spec.mockup.exception import SESpecMockupBrowserMissing
from hscaffold.module.spec.mockup.file.file import MockupFile
from hscaffold.module.spec.mockup.mockup import SpecMockups
from hscaffold.module.spec.mockup.report.report import MockupReport
from tests.extension.registry.throw_away_package import ThrowAwayPackage
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.mockup.generation.stand_in_tool import StandInMockupTool
from tests.module.spec.mockup.helpers import MockupProject


class TestSpecMockups:
    def _lines(self, project: MockupProject, outcome: MockupOutcome) -> List[str]:
        return [line for line in project.output.splitlines() if line.startswith(f"{outcome.value}  ")]

    @pytest.mark.usefixtures("chromium")
    def test_two_screens_of_three_states_give_six_files_that_open_with_no_console_error(self, tmp_path: Path) -> None:
        project = MockupProject(tmp_path)

        code = project.run(StandInMockupTool(MockupProject.CLEAN_HTML))

        expected = sorted(
            f"{stem}-{state}-desktop.html"
            for stem in (MockupProject.FIRST, MockupProject.SECOND)
            for state in MockupProject.STATES
        )
        assert code == ExitCode.SUCCESS
        assert [path.name for path in project.files()] == expected
        assert all(path.parent == project.mockups for path in project.files())
        browser = MockupBrowserFactory(project.files(), BrowserCapture).create()
        asyncio.run(browser.execute())
        assert len(browser.renders) == 6
        assert all(render.is_clean for render in browser.renders)
        assert len(self._lines(project, MockupOutcome.WRITTEN)) == 6

    @pytest.mark.usefixtures("chromium")
    def test_a_second_run_changes_no_file_and_keeps_every_result(self, tmp_path: Path) -> None:
        project = MockupProject(tmp_path)
        project.run(StandInMockupTool(MockupProject.CLEAN_HTML))
        before = project.snapshot()

        code = project.run(StandInMockupTool(MockupProject.CLEAN_HTML))

        assert code == ExitCode.SUCCESS
        assert project.snapshot() == before
        assert len(self._lines(project, MockupOutcome.KEPT)) == 6
        assert self._lines(project, MockupOutcome.WRITTEN) == []

    @pytest.mark.usefixtures("chromium")
    def test_a_real_looking_address_keeps_no_file_and_names_the_screen_and_the_state(self, tmp_path: Path) -> None:
        project = MockupProject(tmp_path)

        code = project.run(StandInMockupTool(MockupProject.LEAKING_HTML))

        assert code == ExitCode.FAILURE
        assert project.files() == []
        assert len(self._lines(project, MockupOutcome.FAILED)) == 6
        assert "S-F6-01" in project.output
        assert "normal" in project.output
        assert "jane.doe@acme-corp.com" in project.output
        assert "Mock-ups: 0 written, 0 kept, 0 skeleton, 6 failed." in project.output

    @pytest.mark.usefixtures("chromium")
    def test_without_an_ai_tool_the_skeleton_shows_the_fields_of_the_entity(self, tmp_path: Path) -> None:
        project = MockupProject(tmp_path, ai_tools=False)

        code = project.run()

        html = project.path(MockupProject.FIRST, "normal").read_text(encoding="utf-8")
        assert code == ExitCode.SUCCESS
        for field in ("name", "email", "status"):
            assert re.search(rf"<th[^>]*>\s*{field}\s*</th>", html)
        assert 'data-placeholder="true"' in html
        assert MockupFile().is_skeleton(project.path(MockupProject.FIRST, "normal"))
        assert len(self._lines(project, MockupOutcome.SKELETON)) == 6
        assert MockupReport.SKELETON_NOTE in project.output

    @pytest.mark.parametrize(("gui", "interface"), [(False, False), (True, False)])
    def test_without_a_graphical_interface_it_says_so_and_writes_nothing(
        self, tmp_path: Path, gui: bool, interface: bool
    ) -> None:
        project = MockupProject(tmp_path, gui=gui, interface=interface)
        missing = str(tmp_path / "no" / "such" / "chromium")

        code = project.run(StandInMockupTool(MockupProject.CLEAN_HTML), browser_path=missing)

        assert code == ExitCode.SUCCESS
        assert SpecMockups.OFF_MESSAGE in project.output
        assert not (project.docs / "04-ux").exists()
        assert project.files() == []

    @pytest.mark.usefixtures("chromium")
    def test_every_file_carries_its_sources_and_its_generator_in_meta_tags(self, tmp_path: Path) -> None:
        project = MockupProject(tmp_path)
        project.run(StandInMockupTool(MockupProject.CLEAN_HTML))

        for path in project.files():
            text = path.read_text(encoding="utf-8")
            sources = MockupFile().sources(path)
            assert sources is not None
            assert re.fullmatch(r"sha256:[0-9a-f]{64}", sources)
            assert f'<meta name="{MockupFile.SOURCES_META}" content="{sources}">' in text
            expected = (
                f'<meta name="{MockupFile.GENERATED_BY_META}" content="hscaffold spec gui mockups (hscaffold 1.2.3)">'
            )
            assert expected in text

    def test_the_generator_names_the_command_and_the_engine_version(self, tmp_path: Path) -> None:
        project = MockupProject(tmp_path)
        flow = SpecMockups(ScopeRoots(project=project.root, home=project.home), "1.2.3")

        assert flow.generated_by() == "hscaffold spec gui mockups (hscaffold 1.2.3)"
        assert SpecMockups.COMMAND == "hscaffold spec gui mockups"
        assert SpecMockups.DEFAULT_MOCKUPS == "04-ux/mockups"

    @pytest.mark.usefixtures("chromium")
    def test_a_state_marked_none_gets_no_file(self, tmp_path: Path) -> None:
        project = MockupProject(tmp_path)
        project.write_screen(MockupProject.FIRST, "U01", "u01-alex", images={"error": "none: a failure no person sees"})

        code = project.run(StandInMockupTool(MockupProject.CLEAN_HTML))

        assert code == ExitCode.SUCCESS
        assert len(project.files()) == 5
        assert not project.path(MockupProject.FIRST, "error").exists()
        assert project.path(MockupProject.SECOND, "error").is_file()

    @pytest.mark.usefixtures("chromium")
    def test_force_draws_every_mockup_again(self, tmp_path: Path) -> None:
        project = MockupProject(tmp_path)
        project.run(StandInMockupTool(MockupProject.CLEAN_HTML))

        code = project.run(StandInMockupTool(MockupProject.CLEAN_HTML), force=True)

        assert code == ExitCode.SUCCESS
        assert len(self._lines(project, MockupOutcome.WRITTEN)) == 6
        assert self._lines(project, MockupOutcome.KEPT) == []

    @pytest.mark.usefixtures("chromium")
    def test_a_screen_filter_draws_one_screen_whatever_the_case(self, tmp_path: Path) -> None:
        project = MockupProject(tmp_path)

        code = project.run(StandInMockupTool(MockupProject.CLEAN_HTML), screen="s-f6-01")

        assert code == ExitCode.SUCCESS
        assert [path.name for path in project.files()] == sorted(
            f"{MockupProject.FIRST}-{state}-desktop.html" for state in MockupProject.STATES
        )

    @pytest.mark.usefixtures("chromium")
    def test_a_page_with_no_states_section_is_skipped_and_the_others_are_drawn(self, tmp_path: Path) -> None:
        project = MockupProject(tmp_path)
        project.write_screen(MockupProject.SECOND, "U02", "u02-sam", states=False)

        code = project.run(StandInMockupTool(MockupProject.CLEAN_HTML))

        assert code == ExitCode.SUCCESS
        assert len(project.files()) == 3
        skipped = [line for line in project.output.splitlines() if line.startswith("skipped  ")]
        assert len(skipped) == 1
        assert f"{MockupProject.SECOND}.md" in skipped[0]

    def test_a_missing_browser_stops_the_run_when_an_interface_is_declared(self, tmp_path: Path) -> None:
        project = MockupProject(tmp_path)
        missing = str(tmp_path / "no" / "such" / "chromium")

        with pytest.raises(SESpecMockupBrowserMissing):
            project.run(StandInMockupTool(MockupProject.CLEAN_HTML), browser_path=missing)

        assert project.files() == []

    def test_a_capture_driver_no_package_registers_is_refused_and_nothing_is_written(self, tmp_path: Path) -> None:
        project = MockupProject(tmp_path)
        harness = project.root / "harness.yaml"
        harness.write_text(
            harness.read_text(encoding="utf-8") + "  capture:\n    driver: no-such-driver\n", encoding="utf-8"
        )
        site = tmp_path / "site"
        site.mkdir()
        package = ThrowAwayPackage(site, "a-capture-package")
        package.declare("hscaffold.captures", "stand-in", "stand_in_module:StandInCapture").install()
        flow = SpecMockups(
            ScopeRoots(project=project.root, home=project.home),
            MockupProject.VERSION,
            adapter=StandInMockupTool(MockupProject.CLEAN_HTML),
            console=TerminalConsole(probe=TtyProbe(interactive=False)),
            registry=Registry(paths=[str(site)]),
        )

        with pytest.raises(SECaptureDriverUnknownError) as caught:
            flow.mockups()

        assert caught.value.EXIT_CODE == ExitCode.USAGE
        for part in ("gui.capture.driver", "no-such-driver", "stand-in"):
            assert part in str(caught.value)
        assert project.files() == []
        assert not (project.docs / "04-ux").exists()

    @pytest.mark.usefixtures("chromium")
    def test_a_persona_page_change_draws_again_only_the_mockups_of_that_persona(self, tmp_path: Path) -> None:
        project = MockupProject(tmp_path)
        project.run(StandInMockupTool(MockupProject.CLEAN_HTML))
        before = project.snapshot()
        project.write_persona("u02-sam", "Sam", extra="Now a team lead.")

        code = project.run(StandInMockupTool(MockupProject.CLEAN_HTML))

        after = project.snapshot()
        assert code == ExitCode.SUCCESS
        for state in MockupProject.STATES:
            first = project.path(MockupProject.FIRST, state).name
            second = project.path(MockupProject.SECOND, state).name
            assert after[first] == before[first]
            assert after[second][0] != before[second][0]
        assert len(self._lines(project, MockupOutcome.WRITTEN)) == 3
        assert len(self._lines(project, MockupOutcome.KEPT)) == 3
