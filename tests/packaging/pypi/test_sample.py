from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tomllib
from pathlib import Path
from types import ModuleType
from typing import Dict

from pydantic import JsonValue

from hscaffold.model.extension.registry.enums import RegistryKind


class TestSamplePack:
    ROOT = Path(__file__).resolve().parents[3]
    SCRIPT = ROOT / "packaging/pypi/sample.py"

    def _module(self) -> ModuleType:
        """Load the script by path, as it is never imported as a package."""
        spec = importlib.util.spec_from_file_location("sample", self.SCRIPT)
        assert spec is not None, self.SCRIPT
        assert spec.loader is not None, self.SCRIPT
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def _parsed(self, folder: Path) -> Dict[str, JsonValue]:
        """Return the pyproject text of a pack in a folder, parsed."""
        return tomllib.loads(self._module().SamplePack(folder).pyproject())

    def _run(self, cwd: Path, env: Dict[str, str]) -> subprocess.CompletedProcess[str]:
        """Run the script as a child process in a folder."""
        return subprocess.run(
            [sys.executable, str(self.SCRIPT)],
            cwd=cwd,
            env=env,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )

    def _environment(self) -> Dict[str, str]:
        """Return the environment of a child process without the folder variable."""
        return {key: value for key, value in os.environ.items() if key != "HSCAFFOLD_SAMPLE_FOLDER"}

    def test_the_pyproject_is_valid_toml_with_the_project_identity(self, tmp_path: Path) -> None:
        module = self._module()
        project = self._parsed(tmp_path)["project"]
        assert isinstance(project, dict)
        assert project["name"] == module.SamplePack.DISTRIBUTION
        assert project["version"] == module.SamplePack.VERSION
        assert project["requires-python"] == ">=3.11"

    def test_the_pyproject_declares_the_throwaway_entry_point(self, tmp_path: Path) -> None:
        project = self._parsed(tmp_path)["project"]
        assert isinstance(project, dict)
        group = RegistryKind.LANGUAGE_PACK.group
        assert group == self._module().SamplePack.GROUP
        assert project["entry-points"] == {group: {"throwaway": "hscaffold_sample_pack:SamplePack"}}

    def test_the_pyproject_uses_the_uv_build_back_end(self, tmp_path: Path) -> None:
        build = self._parsed(tmp_path)["build-system"]
        assert build == {"requires": ["uv_build>=0.12,<0.13"], "build-backend": "uv_build"}

    def test_write_creates_the_folder_with_its_parents_and_returns_it(self, tmp_path: Path) -> None:
        folder = tmp_path / "a" / "b" / "pack"
        pack = self._module().SamplePack(folder)
        assert pack.write() == folder
        assert (folder / "pyproject.toml").read_text(encoding="utf-8") == pack.pyproject()
        assert (folder / "src" / "hscaffold_sample_pack" / "__init__.py").read_bytes() == b""

    def test_a_second_write_leaves_the_same_bytes(self, tmp_path: Path) -> None:
        pack = self._module().SamplePack(tmp_path / "pack")
        pack.write()
        files = [
            tmp_path / "pack" / "pyproject.toml",
            tmp_path / "pack" / "src" / "hscaffold_sample_pack" / "__init__.py",
        ]
        before = [path.read_bytes() for path in files]
        assert pack.write() == tmp_path / "pack"
        assert [path.read_bytes() for path in files] == before

    def test_main_writes_into_the_folder_of_the_variable_and_prints_it(self, tmp_path: Path) -> None:
        folder = tmp_path / "chosen"
        environment = {**self._environment(), "HSCAFFOLD_SAMPLE_FOLDER": str(folder)}
        result = self._run(tmp_path, environment)
        assert result.returncode == 0, result.stderr
        assert result.stdout.splitlines() == [str(folder)]
        assert (folder / "pyproject.toml").is_file()
        assert (folder / "src" / "hscaffold_sample_pack" / "__init__.py").is_file()

    def test_main_without_the_variable_writes_under_build_sample_pack(self, tmp_path: Path) -> None:
        result = self._run(tmp_path, self._environment())
        assert result.returncode == 0, result.stderr
        assert (tmp_path / "build" / "sample-pack" / "pyproject.toml").is_file()
        assert Path(result.stdout.strip()).resolve() == (tmp_path / "build" / "sample-pack").resolve()
