from __future__ import annotations

import re
import tomllib
from pathlib import Path
from typing import List


class TestFreezeGroup:
    ROOT = Path(__file__).resolve().parents[3]

    @staticmethod
    def _name(requirement: str) -> str:
        """Return the normalised project name of one requirement string."""
        match = re.match(r"[A-Za-z0-9_.-]+", requirement.strip())
        assert match is not None, requirement
        return match.group(0).lower().replace("_", "-")

    def _names(self, requirements: List[str]) -> List[str]:
        """Return the normalised names of a list of requirements."""
        return [self._name(requirement) for requirement in requirements]

    def _group(self, name: str) -> List[str]:
        """Return the requirement strings of one dependency group, empty when it is missing."""
        with (self.ROOT / "pyproject.toml").open(mode="rb") as handle:
            data = tomllib.load(handle)
        return [item for item in data.get("dependency-groups", {}).get(name, []) if isinstance(item, str)]

    def test_the_freeze_group_exists(self) -> None:
        with (self.ROOT / "pyproject.toml").open(mode="rb") as handle:
            data = tomllib.load(handle)
        assert "freeze" in data.get("dependency-groups", {})

    def test_the_freeze_group_holds_cx_freeze(self) -> None:
        assert "cx-freeze" in self._names(self._group("freeze"))

    def test_the_freeze_group_is_not_installed_by_default(self) -> None:
        with (self.ROOT / "pyproject.toml").open(mode="rb") as handle:
            data = tomllib.load(handle)
        default_groups = data.get("tool", {}).get("uv", {}).get("default-groups", [])
        assert "freeze" not in default_groups
        assert default_groups != "all"

    def test_the_dev_group_no_longer_holds_cx_freeze(self) -> None:
        assert "cx-freeze" not in self._names(self._group("dev"))

    def test_the_lock_file_has_a_cx_freeze_package(self) -> None:
        with (self.ROOT / "uv.lock").open(mode="rb") as handle:
            lock = tomllib.load(handle)
        names = [package.get("name") for package in lock.get("package", [])]
        assert "cx-freeze" in names

    def test_the_project_dependencies_do_not_hold_cx_freeze(self) -> None:
        with (self.ROOT / "pyproject.toml").open(mode="rb") as handle:
            data = tomllib.load(handle)
        dependencies = [item for item in data.get("project", {}).get("dependencies", []) if isinstance(item, str)]
        assert "cx-freeze" not in self._names(dependencies)
