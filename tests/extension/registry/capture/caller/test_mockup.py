from __future__ import annotations

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.registry.registry import Registry
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.spec.mockup.mockup import SpecMockups
from tests.extension.registry.capture.stand_in_driver import StandInDriver
from tests.module.lifecycle.tty import TtyProbe
from tests.module.spec.screenshot.helpers import ScreenshotProject


class TestMockupCaller:
    def test_the_mock_ups_are_rendered_by_the_driver_the_project_names_and_no_other(
        self, stand_in_registry: Registry, stand_in_project: ScreenshotProject
    ) -> None:
        StandInDriver.calls.clear()
        flow = SpecMockups(
            ScopeRoots(project=stand_in_project.root, home=stand_in_project.home),
            stand_in_project.VERSION,
            console=TerminalConsole(probe=TtyProbe(interactive=False)),
            registry=stand_in_registry,
        )

        code = flow.mockups()

        assert code == ExitCode.SUCCESS
        assert [operation for operation, _, _ in StandInDriver.calls] == ["inspect"] * 12
        assert len({path for _, path, _ in StandInDriver.calls}) == 12
