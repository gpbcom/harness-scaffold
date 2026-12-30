from __future__ import annotations

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.spec.screenshot.screenshot import SpecScreenshots
from tests.extension.registry.capture.stand_in_driver import StandInDriver
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.screenshot.helpers import ScreenshotProject


class TestScreenshotCaller:
    def test_the_screenshots_are_taken_by_the_driver_the_project_names_and_no_other(
        self, stand_in_registry: Registry, stand_in_project: ScreenshotProject
    ) -> None:
        StandInDriver.calls.clear()
        flow = SpecScreenshots(
            ScopeRoots(project=stand_in_project.root, home=stand_in_project.home),
            stand_in_project.VERSION,
            console=TerminalConsole(probe=TtyProbe(interactive=False)),
            registry=stand_in_registry,
        )

        code = flow.screenshots()

        assert code == ExitCode.SUCCESS
        assert [path.name for path in stand_in_project.pngs()] == stand_in_project.names()
        assert [operation for operation, _, _ in StandInDriver.calls] == ["capture"] * 24
        assert {path.read_bytes() for path in stand_in_project.pngs()} == {StandInDriver.PNG}
        assert {entry["browser"] for entry in stand_in_project.entries()} == {"stand-in"}
