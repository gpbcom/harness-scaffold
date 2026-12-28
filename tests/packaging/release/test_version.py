from __future__ import annotations

import importlib.metadata
import importlib.util
import re
import tomllib
from pathlib import Path
from types import ModuleType
from typing import ClassVar


class TestProjectVersion:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]

    def _version(self) -> str:
        with open(self.ROOT / "pyproject.toml", "rb") as source:
            return tomllib.load(source)["project"]["version"]

    def _module(self) -> ModuleType:
        """Load the script by path, as it is never a package."""
        spec = importlib.util.spec_from_file_location("plan", self.ROOT / "packaging" / "release" / "plan.py")
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_the_project_version_is_a_final_release_version(self) -> None:
        assert re.fullmatch(r"\d+\.\d+\.\d+", self._version())

    def test_the_project_version_is_at_least_one_zero(self) -> None:
        assert int(self._version().split(".")[0]) >= 1

    def test_the_release_tag_of_the_version_publishes_it(self) -> None:
        version = self._version()
        release_plan = self._module().ReleasePlan
        project_version = release_plan.project_version(self.ROOT / "pyproject.toml")

        plan = release_plan("push", "tag", f"v{version}", False, project_version)

        assert plan.version() == version
        assert plan.release_tag() is True
        assert plan.publish() is True

    def test_the_lock_records_the_project_version(self) -> None:
        with open(self.ROOT / "uv.lock", "rb") as source:
            packages = tomllib.load(source)["package"]

        locked = [package["version"] for package in packages if package["name"] == "harness-scaffold"]

        assert locked == [self._version()]

    def test_the_installed_package_has_the_project_version(self) -> None:
        assert importlib.metadata.version("harness-scaffold") == self._version()
