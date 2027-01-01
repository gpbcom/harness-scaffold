from __future__ import annotations

import tomllib
from pathlib import Path
from typing import ClassVar

import pytest

from tests.layout.documentation.demo.check import DemoCheck
from tests.layout.documentation.demo.storyboard.storyboard import Storyboard


class TestDemoSources:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]

    def test_the_committed_sources_pass_the_check(self) -> None:
        assert DemoCheck(self.ROOT).problems() == []

    def test_the_storyboard_shows_the_version_of_the_project(self) -> None:
        project = tomllib.loads((self.ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]

        assert Storyboard.read(self.ROOT / DemoCheck.STORYBOARD).version == project["version"]

    @pytest.mark.parametrize("name", ["assets/demo/hscaffold-demo.gif", "assets/demo/hscaffold-demo.txt"])
    def test_the_rendered_file_is_committed(self, name: str) -> None:
        assert (self.ROOT / name).is_file()

    @pytest.mark.parametrize("folder", ["assets", "docs", "packaging/demo"])
    def test_no_mp4_is_committed(self, folder: str) -> None:
        assert list((self.ROOT / folder).rglob("*.mp4")) == []
