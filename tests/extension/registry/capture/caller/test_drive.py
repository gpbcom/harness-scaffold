from __future__ import annotations

import asyncio
from pathlib import Path

import yaml

from hscaffold.extension.registry.registry import Registry
from hscaffold.model.core.config.interface.enums import InterfaceKind
from hscaffold.model.core.config.interface.gui.config import GuiConfig
from hscaffold.model.module.adoption.screen.enums import ScreenOrigin
from hscaffold.model.module.adoption.screen.found.found import FoundScreen
from hscaffold.module.adoption.screen.drive.drive import ScreenDrive
from tests.extension.registry.capture.stand_in_driver import StandInDriver
from tests.module.spec.screenshot.helpers import ScreenshotProject


class TestDriveCaller:
    BASE_URL = "http://127.0.0.1:8000"

    def test_the_application_is_driven_by_the_driver_the_project_names_and_no_other(
        self, tmp_path: Path, stand_in_registry: Registry, stand_in_project: ScreenshotProject
    ) -> None:
        StandInDriver.calls.clear()
        document = yaml.safe_load((stand_in_project.root / "harness.yaml").read_text(encoding="utf-8"))
        gui = GuiConfig.model_validate(document["gui"])
        output = tmp_path / "shots"
        output.mkdir()
        screen = FoundScreen(
            interface="backoffice",
            kind=InterfaceKind.WEB,
            route="/users",
            origin=ScreenOrigin.ROUTE,
            file="pages.py",
            line=1,
            pack="python",
        )
        drive = ScreenDrive(gui, gui.interfaces[0], self.BASE_URL, output, registry=stand_in_registry)

        screens, misses = asyncio.run(drive.drive([screen], None))

        assert misses == []
        assert [found.states for found in screens] == [sorted(stand_in_project.STATES)]
        assert sorted(StandInDriver.calls) == [
            ("capture", str(output / f"{index}.png"), self.BASE_URL) for index in range(3)
        ]
