from __future__ import annotations

import re
import tomllib
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue, TypeAdapter

from hscaffold.extension.registry.registry import Registry
from hscaffold.model.extension.registry.enums import RegistryKind


class TestDeclaration:
    PYPROJECT = Path(__file__).resolve().parents[4] / "pyproject.toml"
    TARGET = "hscaffold.extension.adapter.capture.playwright.playwright:BrowserCapture"

    def a_project(self) -> Dict[str, JsonValue]:
        return tomllib.loads(self.PYPROJECT.read_text(encoding="utf-8"))["project"]

    def names(self, requirements: List[str]) -> List[str]:
        return [re.split(r"[\s\[<>=!~;]", requirement, maxsplit=1)[0].lower() for requirement in requirements]

    def test_capture_is_a_kind_of_the_registry_with_its_own_group(self) -> None:
        kinds = Registry().kinds()

        assert RegistryKind.CAPTURE in kinds
        assert RegistryKind.CAPTURE.group == "hscaffold.captures"

    def test_the_engine_declares_playwright_as_a_capture_driver(self) -> None:
        groups = TypeAdapter(Dict[str, Dict[str, str]]).validate_python(self.a_project()["entry-points"])

        assert groups.get("hscaffold.captures", {}).get("playwright") == self.TARGET

    def test_playwright_is_only_installed_with_the_gui_extra(self) -> None:
        project = self.a_project()

        required = TypeAdapter(List[str]).validate_python(project["dependencies"])
        extras = TypeAdapter(Dict[str, List[str]]).validate_python(project["optional-dependencies"])
        assert "playwright" not in self.names(required)
        assert "playwright" in self.names(extras.get("gui", []))
