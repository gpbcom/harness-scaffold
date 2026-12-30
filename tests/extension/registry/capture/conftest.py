from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import Callable

# Third-party imports
import pytest

# First-party imports
from hscaffold.extension.registry.registry import Registry
from tests.extension.registry.throw_away_package import ThrowAwayPackage
from tests.module.spec.screenshot.helpers import ScreenshotProject


@pytest.fixture
def stand_in_registry(site: Path, install_package: Callable[[str], ThrowAwayPackage]) -> Registry:
    target = "tests.extension.registry.capture.stand_in_driver:StandInDriver"
    install_package("acme-capture").declare("hscaffold.captures", "stand-in", target).install()
    return Registry(paths=[str(site), *sys.path])


@pytest.fixture
def stand_in_project(tmp_path: Path) -> ScreenshotProject:
    """A project with one web interface, its screens and mock-ups, whose ``gui.capture.driver`` is ``stand-in``."""
    project = ScreenshotProject(tmp_path)
    harness = project.root / "harness.yaml"
    text = harness.read_text(encoding="utf-8")
    harness.write_text(text + "  capture:\n    driver: stand-in\n", encoding="utf-8")
    return project
