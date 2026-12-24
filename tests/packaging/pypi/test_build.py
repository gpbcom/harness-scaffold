from __future__ import annotations

import configparser
import importlib.util
import shutil
import subprocess
import tomllib
import zipfile
from pathlib import Path
from types import ModuleType
from typing import Dict, List

import pytest
from pydantic import JsonValue

ROOT = Path(__file__).resolve().parents[3]


@pytest.mark.skipif(shutil.which("uv") is None, reason="uv is not installed.")
class TestBuild:
    CLASSIFIERS = (
        "Environment :: Console",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3 :: Only",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Programming Language :: Python :: 3.14",
    )
    URLS = (
        "Homepage, https://github.com/gpbcom/harness-scaffold",
        "Repository, https://github.com/gpbcom/harness-scaffold",
        "Issues, https://github.com/gpbcom/harness-scaffold/issues",
    )
    GROUPS = ("hscaffold.ai_tools", "hscaffold.git_hosts", "hscaffold.language_packs", "hscaffold.pm_tools")

    @pytest.fixture(scope="class")
    def dist(self, tmp_path_factory: pytest.TempPathFactory) -> Path:
        folder = tmp_path_factory.mktemp("dist")
        subprocess.run(["uv", "build", "--out-dir", str(folder)], cwd=ROOT, check=True, timeout=240)
        return folder

    def _module(self) -> ModuleType:
        path = ROOT / "packaging/pypi/metadata.py"
        spec = importlib.util.spec_from_file_location("metadata", path)
        assert spec is not None
        assert spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _headers(self, dist: Path) -> Dict[str, List[str]]:
        metadata = self._module().DistributionMetadata(dist)
        return {header.name: header.values for header in metadata.headers(metadata.wheel())}

    def _wheel_text(self, dist: Path, suffix: str) -> str:
        wheel = self._module().DistributionMetadata(dist).wheel()
        with zipfile.ZipFile(wheel) as archive:
            names = [name for name in archive.namelist() if name.endswith(suffix)]
            assert len(names) == 1
            return archive.read(names[0]).decode("utf-8")

    def _project(self) -> Dict[str, JsonValue]:
        document = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        project = document["project"]
        assert isinstance(project, dict)
        return project

    def test_the_real_build_has_no_problem(self, dist: Path) -> None:
        assert self._module().DistributionMetadata(dist).problems() == []

    def test_the_wheel_holds_the_seven_classifiers_and_no_licence_one(self, dist: Path) -> None:
        classifiers = self._headers(dist)["Classifier"]
        assert sorted(classifiers) == sorted(self.CLASSIFIERS)
        assert not [value for value in classifiers if value.startswith("License ::")]

    def test_the_wheel_holds_the_three_project_urls(self, dist: Path) -> None:
        assert sorted(self._headers(dist)["Project-URL"]) == sorted(self.URLS)

    def test_the_wheel_names_the_apache_licence(self, dist: Path) -> None:
        assert self._headers(dist)["License-Expression"] == ["Apache-2.0"]

    def test_the_wheel_requires_python_3_11_or_later(self, dist: Path) -> None:
        assert self._headers(dist)["Requires-Python"] == [">=3.11"]

    def test_the_console_script_points_to_the_command(self, dist: Path) -> None:
        scripts = self._module().DistributionMetadata(dist).scripts()
        assert [(script.name, script.target) for script in scripts] == [
            ("hscaffold", "hscaffold.command.hscaffold:HscaffoldCommand.main")
        ]

    def test_the_wheel_lists_the_entry_points_of_the_four_groups(self, dist: Path) -> None:
        declared = self._project()["entry-points"]
        parser = configparser.ConfigParser(delimiters=("=",))
        parser.optionxform = str  # type: ignore[assignment,method-assign]
        parser.read_string(self._wheel_text(dist, ".dist-info/entry_points.txt"))
        for group in self.GROUPS:
            assert isinstance(declared, dict)
            assert dict(parser[group]) == declared[group]

    @pytest.mark.parametrize("name", ["hscaffold/conf/app.yaml", "hscaffold/conf/logger.yaml"])
    def test_the_wheel_holds_the_configuration_files(self, dist: Path, name: str) -> None:
        wheel = self._module().DistributionMetadata(dist).wheel()
        with zipfile.ZipFile(wheel) as archive:
            assert name in archive.namelist()

    def test_the_wheel_version_is_the_project_version(self, dist: Path) -> None:
        version = self._project()["version"]
        assert self._module().DistributionMetadata(dist).version() == version
